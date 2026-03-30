#!/usr/bin/env python3
"""
押金管理服务
提供押金余额查询、预留、释放和扣除功能
为后续对接哈希时间锁预留接口
"""

import os
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# --- 日志配置 ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DepositService")


class DepositService:
    """押金管理服务"""
    
    def __init__(self, merchant_id: Optional[str] = None):
        """
        初始化押金管理服务
        
        Args:
            merchant_id: 商家ID（可选，用于多商家场景）
        """
        self.merchant_id = merchant_id or os.getenv("MERCHANT_ID", "default_merchant")
        
        # 模拟押金数据存储（实际应使用数据库或哈希时间锁）
        # 格式：{merchant_id: {"balance": float, "reserved": Dict[str, float]}}
        self._deposit_storage: Dict[str, Dict[str, Any]] = {}
        
        # 从环境变量读取初始押金余额
        initial_balance = float(os.getenv("MERCHANT_DEPOSIT_BALANCE", "1000.0"))
        self._deposit_storage[self.merchant_id] = {
            "balance": initial_balance,
            "reserved": {}  # {order_id: amount}
        }
        
        logger.info(f"✅ [DepositService] 初始化完成: merchant_id={self.merchant_id}, 初始余额={initial_balance:.2f}")
    
    def check_deposit_balance(self, merchant_id: Optional[str] = None) -> Dict[str, Any]:
        """
        检查押金余额
        
        Args:
            merchant_id: 商家ID（可选，默认使用初始化时的merchant_id）
        
        Returns:
            包含余额信息的字典
        """
        try:
            target_merchant_id = merchant_id or self.merchant_id
            
            # TODO: 后续对接哈希时间锁时，这里应该调用哈希时间锁接口查询实际余额
            # 当前使用模拟实现
            if target_merchant_id not in self._deposit_storage:
                # 如果商家不存在，初始化默认余额
                initial_balance = float(os.getenv("MERCHANT_DEPOSIT_BALANCE", "1000.0"))
                self._deposit_storage[target_merchant_id] = {
                    "balance": initial_balance,
                    "reserved": {}
                }
            
            merchant_data = self._deposit_storage[target_merchant_id]
            total_balance = merchant_data["balance"]
            reserved_amount = sum(merchant_data["reserved"].values())
            available_balance = total_balance - reserved_amount
            
            logger.info(f"💰 [DepositService] 查询押金余额: merchant_id={target_merchant_id}, 总余额={total_balance:.2f}, 已预留={reserved_amount:.2f}, 可用余额={available_balance:.2f}")
            
            return {
                "success": True,
                "merchant_id": target_merchant_id,
                "total_balance": total_balance,
                "reserved_amount": reserved_amount,
                "available_balance": available_balance,
                "reserved_details": merchant_data["reserved"].copy(),
                "message": f"押金余额查询成功: 总余额={total_balance:.2f}, 可用余额={available_balance:.2f}"
            }
        
        except Exception as e:
            logger.error(f"❌ [DepositService] 查询押金余额失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": f"查询押金余额失败: {str(e)}"
            }
    
    def reserve_deposit(
        self,
        order_id: str,
        amount: float,
        merchant_id: Optional[str] = None,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        预留押金（为仲裁费用）
        
        Args:
            order_id: 订单ID
            amount: 预留金额
            merchant_id: 商家ID（可选，默认使用初始化时的merchant_id）
            reason: 预留原因（可选）
        
        Returns:
            包含预留结果的字典
        """
        try:
            target_merchant_id = merchant_id or self.merchant_id
            
            # 检查余额
            balance_result = self.check_deposit_balance(target_merchant_id)
            if not balance_result.get("success"):
                return balance_result
            
            available_balance = balance_result["available_balance"]
            
            if available_balance < amount:
                logger.warning(f"❌ [DepositService] 押金余额不足: 需要 {amount:.2f}, 可用 {available_balance:.2f}")
                return {
                    "success": False,
                    "error": f"押金余额不足: 需要 {amount:.2f}, 可用 {available_balance:.2f}",
                    "required": amount,
                    "available": available_balance
                }
            
            # TODO: 后续对接哈希时间锁时，这里应该调用哈希时间锁接口预留押金
            # 当前使用模拟实现：在内存中记录预留
            
            if target_merchant_id not in self._deposit_storage:
                initial_balance = float(os.getenv("MERCHANT_DEPOSIT_BALANCE", "1000.0"))
                self._deposit_storage[target_merchant_id] = {
                    "balance": initial_balance,
                    "reserved": {}
                }
            
            merchant_data = self._deposit_storage[target_merchant_id]
            
            # 检查订单是否已预留
            if order_id in merchant_data["reserved"]:
                logger.warning(f"⚠️ [DepositService] 订单 {order_id} 已预留押金: {merchant_data['reserved'][order_id]:.2f}")
                return {
                    "success": False,
                    "error": f"订单 {order_id} 已预留押金",
                    "existing_reservation": merchant_data["reserved"][order_id]
                }
            
            # 预留押金
            merchant_data["reserved"][order_id] = amount
            new_available = available_balance - amount
            
            logger.info(f"✅ [DepositService] 押金预留成功: order_id={order_id}, 金额={amount:.2f}, 剩余可用={new_available:.2f}, 原因={reason or '仲裁费用预留'}")
            
            return {
                "success": True,
                "merchant_id": target_merchant_id,
                "order_id": order_id,
                "amount": amount,
                "reserved_at": datetime.now().isoformat(),
                "reason": reason or "仲裁费用预留",
                "available_balance": new_available,
                "message": f"押金预留成功: {amount:.2f}, 剩余可用余额: {new_available:.2f}"
            }
        
        except Exception as e:
            logger.error(f"❌ [DepositService] 预留押金失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": f"预留押金失败: {str(e)}"
            }
    
    def release_deposit(
        self,
        order_id: str,
        merchant_id: Optional[str] = None,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        释放预留的押金
        
        Args:
            order_id: 订单ID
            merchant_id: 商家ID（可选，默认使用初始化时的merchant_id）
            reason: 释放原因（可选）
        
        Returns:
            包含释放结果的字典
        """
        try:
            target_merchant_id = merchant_id or self.merchant_id
            
            if target_merchant_id not in self._deposit_storage:
                return {
                    "success": False,
                    "error": f"商家 {target_merchant_id} 不存在"
                }
            
            merchant_data = self._deposit_storage[target_merchant_id]
            
            if order_id not in merchant_data["reserved"]:
                logger.warning(f"⚠️ [DepositService] 订单 {order_id} 没有预留押金")
                return {
                    "success": False,
                    "error": f"订单 {order_id} 没有预留押金"
                }
            
            # 获取预留金额
            reserved_amount = merchant_data["reserved"][order_id]
            
            # TODO: 后续对接哈希时间锁时，这里应该调用哈希时间锁接口释放预留
            # 当前使用模拟实现：从预留记录中移除
            
            # 释放押金
            del merchant_data["reserved"][order_id]
            
            # 重新计算可用余额
            balance_result = self.check_deposit_balance(target_merchant_id)
            available_balance = balance_result.get("available_balance", 0)
            
            logger.info(f"✅ [DepositService] 押金释放成功: order_id={order_id}, 金额={reserved_amount:.2f}, 可用余额={available_balance:.2f}, 原因={reason or '押金释放'}")
            
            return {
                "success": True,
                "merchant_id": target_merchant_id,
                "order_id": order_id,
                "released_amount": reserved_amount,
                "released_at": datetime.now().isoformat(),
                "reason": reason or "押金释放",
                "available_balance": available_balance,
                "message": f"押金释放成功: {reserved_amount:.2f}, 可用余额: {available_balance:.2f}"
            }
        
        except Exception as e:
            logger.error(f"❌ [DepositService] 释放押金失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": f"释放押金失败: {str(e)}"
            }
    
    def deduct_deposit(
        self,
        order_id: str,
        amount: Optional[float] = None,
        merchant_id: Optional[str] = None,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        实际扣除押金
        
        Args:
            order_id: 订单ID
            amount: 扣除金额（可选，如果不提供则扣除该订单的预留金额）
            merchant_id: 商家ID（可选，默认使用初始化时的merchant_id）
            reason: 扣除原因（可选）
        
        Returns:
            包含扣除结果的字典
        """
        try:
            target_merchant_id = merchant_id or self.merchant_id
            
            if target_merchant_id not in self._deposit_storage:
                return {
                    "success": False,
                    "error": f"商家 {target_merchant_id} 不存在"
                }
            
            merchant_data = self._deposit_storage[target_merchant_id]
            
            # 确定扣除金额
            if amount is None:
                # 如果没有指定金额，扣除该订单的预留金额
                if order_id not in merchant_data["reserved"]:
                    return {
                        "success": False,
                        "error": f"订单 {order_id} 没有预留押金，无法扣除"
                    }
                deduct_amount = merchant_data["reserved"][order_id]
            else:
                deduct_amount = amount
                # 如果指定了金额，检查是否有预留
                if order_id in merchant_data["reserved"]:
                    reserved_amount = merchant_data["reserved"][order_id]
                    if abs(deduct_amount - reserved_amount) > 0.01:
                        logger.warning(f"⚠️ [DepositService] 扣除金额 {deduct_amount:.2f} 与预留金额 {reserved_amount:.2f} 不一致")
            
            # 检查余额是否足够
            total_balance = merchant_data["balance"]
            if total_balance < deduct_amount:
                return {
                    "success": False,
                    "error": f"押金余额不足: 需要 {deduct_amount:.2f}, 总余额 {total_balance:.2f}",
                    "required": deduct_amount,
                    "available": total_balance
                }
            
            # TODO: 后续对接哈希时间锁时，这里应该调用哈希时间锁接口实际扣除押金
            # 当前使用模拟实现：从总余额中扣除，并移除预留记录
            
            # 扣除押金
            merchant_data["balance"] -= deduct_amount
            
            # 如果该订单有预留记录，移除预留记录
            if order_id in merchant_data["reserved"]:
                del merchant_data["reserved"][order_id]
            
            new_balance = merchant_data["balance"]
            reserved_amount = sum(merchant_data["reserved"].values())
            available_balance = new_balance - reserved_amount
            
            logger.info(f"✅ [DepositService] 押金扣除成功: order_id={order_id}, 金额={deduct_amount:.2f}, 新余额={new_balance:.2f}, 可用余额={available_balance:.2f}, 原因={reason or '押金扣除'}")
            
            return {
                "success": True,
                "merchant_id": target_merchant_id,
                "order_id": order_id,
                "deducted_amount": deduct_amount,
                "deducted_at": datetime.now().isoformat(),
                "reason": reason or "押金扣除",
                "new_balance": new_balance,
                "available_balance": available_balance,
                "message": f"押金扣除成功: {deduct_amount:.2f}, 新余额: {new_balance:.2f}, 可用余额: {available_balance:.2f}"
            }
        
        except Exception as e:
            logger.error(f"❌ [DepositService] 扣除押金失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": f"扣除押金失败: {str(e)}"
            }


# ==============================================================================
#  单例实例（可选）
# ==============================================================================
_deposit_service_instance: Optional[DepositService] = None


def get_deposit_service(merchant_id: Optional[str] = None) -> DepositService:
    """
    获取押金管理服务单例
    
    Args:
        merchant_id: 商家ID（可选）
    
    Returns:
        DepositService 实例
    """
    global _deposit_service_instance
    if _deposit_service_instance is None:
        _deposit_service_instance = DepositService(merchant_id)
    return _deposit_service_instance
