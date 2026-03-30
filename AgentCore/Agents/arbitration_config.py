#!/usr/bin/env python3
"""
仲裁费用配置
提供仲裁费用的计算方式、默认金额和计算规则配置
"""

import os
from typing import Dict, Any
from enum import Enum


class FeeCalculationMethod(Enum):
    """仲裁费用计算方式枚举"""
    FIXED = "fixed"              # 固定金额
    PERCENTAGE = "percentage"    # 按订单金额比例
    AUTO = "auto"                # 自动选择（固定金额或比例，取较大值）


class ArbitrationFeeConfig:
    """仲裁费用配置类"""
    
    # ==============================================================================
    #  基础配置
    # ==============================================================================
    
    # 默认仲裁费用金额（USD）
    DEFAULT_ARBITRATION_FEE = float(os.getenv("DEFAULT_ARBITRATION_FEE", "5.0"))
    
    # 仲裁费用计算方式
    # 可选值: "fixed"（固定金额）, "percentage"（按比例）, "auto"（自动选择）
    FEE_CALCULATION_METHOD = os.getenv("ARBITRATION_FEE_METHOD", "auto").lower()
    
    # 仲裁费用比例（当使用 percentage 或 auto 方式时）
    # 例如: 0.02 表示订单金额的 2%
    FEE_PERCENTAGE = float(os.getenv("ARBITRATION_FEE_PERCENTAGE", "0.02"))
    
    # 最小仲裁费用（USD）
    MIN_ARBITRATION_FEE = float(os.getenv("MIN_ARBITRATION_FEE", "5.0"))
    
    # 最大仲裁费用（USD）
    MAX_ARBITRATION_FEE = float(os.getenv("MAX_ARBITRATION_FEE", "100.0"))
    
    # ==============================================================================
    #  费用计算规则
    # ==============================================================================
    
    @classmethod
    def calculate_fee(cls, order_amount: float, method: str = None) -> float:
        """
        计算仲裁费用
        
        Args:
            order_amount: 订单金额
            method: 计算方式（可选，默认使用配置的方式）
                - "fixed": 固定金额
                - "percentage": 按订单金额比例
                - "auto": 自动选择（固定金额或比例，取较大值）
        
        Returns:
            仲裁费用金额
        """
        calculation_method = method or cls.FEE_CALCULATION_METHOD
        
        if calculation_method == FeeCalculationMethod.FIXED.value:
            fee = cls.DEFAULT_ARBITRATION_FEE
        elif calculation_method == FeeCalculationMethod.PERCENTAGE.value:
            fee = order_amount * cls.FEE_PERCENTAGE
        else:  # "auto"
            # 自动选择：固定费用或订单金额的百分比，取较大值
            fixed_fee = cls.DEFAULT_ARBITRATION_FEE
            percentage_fee = order_amount * cls.FEE_PERCENTAGE
            fee = max(fixed_fee, percentage_fee)
        
        # 应用最小值和最大值限制
        fee = max(cls.MIN_ARBITRATION_FEE, min(fee, cls.MAX_ARBITRATION_FEE))
        
        return round(fee, 2)
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """
        获取配置字典
        
        Returns:
            包含所有配置项的字典
        """
        return {
            "default_fee": cls.DEFAULT_ARBITRATION_FEE,
            "calculation_method": cls.FEE_CALCULATION_METHOD,
            "fee_percentage": cls.FEE_PERCENTAGE,
            "min_fee": cls.MIN_ARBITRATION_FEE,
            "max_fee": cls.MAX_ARBITRATION_FEE
        }
    
    @classmethod
    def validate_config(cls) -> Dict[str, Any]:
        """
        验证配置是否有效
        
        Returns:
            包含验证结果的字典
        """
        errors = []
        warnings = []
        
        # 验证计算方式
        valid_methods = [e.value for e in FeeCalculationMethod]
        if cls.FEE_CALCULATION_METHOD not in valid_methods:
            errors.append(f"无效的计算方式: {cls.FEE_CALCULATION_METHOD}，有效值: {valid_methods}")
        
        # 验证费用范围
        if cls.DEFAULT_ARBITRATION_FEE < 0:
            errors.append("默认仲裁费用不能为负数")
        
        if cls.FEE_PERCENTAGE < 0 or cls.FEE_PERCENTAGE > 1:
            warnings.append(f"费用比例 {cls.FEE_PERCENTAGE} 不在合理范围内（0-1）")
        
        if cls.MIN_ARBITRATION_FEE < 0:
            errors.append("最小仲裁费用不能为负数")
        
        if cls.MAX_ARBITRATION_FEE < cls.MIN_ARBITRATION_FEE:
            errors.append(f"最大仲裁费用 {cls.MAX_ARBITRATION_FEE} 不能小于最小费用 {cls.MIN_ARBITRATION_FEE}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }


# ==============================================================================
#  配置实例（可直接使用）
# ==============================================================================
arbitration_fee_config = ArbitrationFeeConfig()
