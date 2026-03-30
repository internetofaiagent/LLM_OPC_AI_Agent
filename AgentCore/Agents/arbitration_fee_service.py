#!/usr/bin/env python3
"""
仲裁费用结算服务
提供仲裁费用的计算、结算、退款和押金扣除功能
"""

import os
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# --- A2A 库导入 ---
from python_a2a import A2AClient

# --- 日志配置 ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ArbitrationFeeService")


class ArbitrationFeeService:
    """仲裁费用结算服务"""
    
    def __init__(self):
        """初始化费用结算服务"""
        # 默认仲裁费用配置
        self.default_fee = float(os.getenv("DEFAULT_ARBITRATION_FEE", "5.0"))
        self.fee_percentage = float(os.getenv("ARBITRATION_FEE_PERCENTAGE", "0.02"))  # 2%
        self.min_fee = float(os.getenv("MIN_ARBITRATION_FEE", "5.0"))
        self.max_fee = float(os.getenv("MAX_ARBITRATION_FEE", "100.0"))
        
        logger.info(f"✅ [ArbitrationFeeService] 初始化完成")
        logger.info(f"   默认费用: {self.default_fee}, 费用比例: {self.fee_percentage * 100}%, 最小费用: {self.min_fee}, 最大费用: {self.max_fee}")
    
    def calculate_arbitration_fee(self, order_amount: float, method: str = "auto") -> float:
        """
        计算仲裁费用
        
        Args:
            order_amount: 订单金额
            method: 计算方式 ("auto", "fixed", "percentage")
                - "auto": 自动选择（固定费用或订单金额的百分比，取较大值）
                - "fixed": 固定费用
                - "percentage": 按订单金额百分比
        
        Returns:
            仲裁费用金额
        """
        try:
            if method == "fixed":
                fee = self.default_fee
            elif method == "percentage":
                fee = order_amount * self.fee_percentage
            else:  # "auto"
                # 自动选择：固定费用或订单金额的百分比，取较大值
                fixed_fee = self.default_fee
                percentage_fee = order_amount * self.fee_percentage
                fee = max(fixed_fee, percentage_fee)
            
            # 应用最小值和最大值限制
            fee = max(self.min_fee, min(fee, self.max_fee))
            
            logger.info(f"💰 [ArbitrationFeeService] 计算仲裁费用: 订单金额={order_amount:.2f}, 方式={method}, 费用={fee:.2f}")
            
            return round(fee, 2)
        
        except Exception as e:
            logger.error(f"❌ [ArbitrationFeeService] 计算仲裁费用失败: {e}")
            # 返回默认费用
            return self.default_fee
    
    def settle_arbitration_fee(
        self,
        responsible_party: str,
        arbitration_fee: float,
        case_id: str,
        order_id: str,
        user_agent_url: Optional[str] = None,
        merchant_agent_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        结算仲裁费用（扣除/退还）
        
        Args:
            responsible_party: 责任方 ("user", "merchant", "both")
            arbitration_fee: 仲裁费用金额
            case_id: 仲裁案例ID
            order_id: 订单ID
            user_agent_url: 用户Agent URL（可选）
            merchant_agent_url: 商家Agent URL（可选）
        
        Returns:
            包含结算结果的字典
        """
        try:
            logger.info(f"💰 [ArbitrationFeeService] 开始结算仲裁费用: 责任方={responsible_party}, 费用={arbitration_fee:.2f}")
            
            if responsible_party == "user":
                # 用户为责任方：用户扣除费用，商家退还费用
                loser = "user"
                winner = "merchant"
            elif responsible_party == "merchant":
                # 商家为责任方：商家扣除费用，用户退还费用
                loser = "merchant"
                winner = "user"
            elif responsible_party == "both":
                # 双方都有责任：各承担一半
                user_result = self.refund_user_fee(order_id, case_id, arbitration_fee / 2, user_agent_url)
                merchant_result = self.deduct_merchant_deposit(order_id, case_id, arbitration_fee / 2, merchant_agent_url)
                
                return {
                    "success": True,
                    "settlement_type": "partial",
                    "user_deduction": arbitration_fee / 2,
                    "merchant_deduction": arbitration_fee / 2,
                    "user_result": user_result,
                    "merchant_result": merchant_result,
                    "message": f"双方各承担一半费用: 用户 {arbitration_fee / 2:.2f}, 商家 {arbitration_fee / 2:.2f}"
                }
            else:
                return {
                    "success": False,
                    "error": f"无效的责任方: {responsible_party}"
                }
            
            # 单方责任：输方扣除，胜方退还
            if loser == "user":
                loser_result = self.refund_user_fee(order_id, case_id, arbitration_fee, user_agent_url)
            else:  # merchant
                loser_result = self.deduct_merchant_deposit(order_id, case_id, arbitration_fee, merchant_agent_url)
            
            if winner == "user":
                winner_result = self.refund_user_fee(order_id, case_id, arbitration_fee, user_agent_url)
            else:  # merchant
                winner_result = self.deduct_merchant_deposit(order_id, case_id, arbitration_fee, merchant_agent_url, action="release")
            
            logger.info(f"✅ [ArbitrationFeeService] 费用结算完成: {loser}扣除 {arbitration_fee:.2f}, {winner}退还 {arbitration_fee:.2f}")
            
            return {
                "success": True,
                "settlement_type": "full",
                "loser": loser,
                "winner": winner,
                "amount": arbitration_fee,
                "loser_result": loser_result,
                "winner_result": winner_result,
                "message": f"费用结算完成: {loser}扣除 {arbitration_fee:.2f}, {winner}退还 {arbitration_fee:.2f}"
            }
        
        except Exception as e:
            logger.error(f"❌ [ArbitrationFeeService] 费用结算失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": f"费用结算失败: {str(e)}"
            }
    
    def refund_user_fee(
        self,
        order_id: str,
        case_id: str,
        amount: float,
        user_agent_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        退还用户仲裁费用
        
        Args:
            order_id: 订单ID
            case_id: 仲裁案例ID
            amount: 退还金额
            user_agent_url: 用户Agent URL（可选）
        
        Returns:
            包含处理结果的字典
        """
        try:
            logger.info(f"💰 [ArbitrationFeeService] 退还用户仲裁费用: 订单={order_id}, 金额={amount:.2f}")
            
            # TODO: 实际实现中，这里应该调用支付系统接口退还用户费用
            # 当前仅记录状态，实际退款需要对接支付系统（如支付宝、微信支付等）
            
            # 如果提供了用户Agent URL，可以通知用户Agent
            if user_agent_url:
                try:
                    client = A2AClient(user_agent_url)
                    notification = {
                        "type": "arbitration_fee_refund",
                        "order_id": order_id,
                        "case_id": case_id,
                        "amount": amount,
                        "timestamp": datetime.now().isoformat()
                    }
                    response = client.ask(json.dumps(notification, ensure_ascii=False))
                    logger.info(f"✅ [ArbitrationFeeService] 用户Agent通知已发送")
                except Exception as e:
                    logger.warning(f"⚠️ [ArbitrationFeeService] 通知用户Agent失败: {e}")
            
            return {
                "success": True,
                "action": "refund_user_fee",
                "order_id": order_id,
                "case_id": case_id,
                "amount": amount,
                "message": f"用户仲裁费用已退还: {amount:.2f} (实际退款需对接支付系统)"
            }
        
        except Exception as e:
            logger.error(f"❌ [ArbitrationFeeService] 退还用户费用失败: {e}")
            return {
                "success": False,
                "error": f"退还用户费用失败: {str(e)}"
            }
    
    def deduct_merchant_deposit(
        self,
        order_id: str,
        case_id: str,
        amount: float,
        merchant_agent_url: Optional[str] = None,
        action: str = "deduct"
    ) -> Dict[str, Any]:
        """
        从商家押金扣除（或释放）仲裁费用
        
        Args:
            order_id: 订单ID
            case_id: 仲裁案例ID
            amount: 扣除/释放金额
            merchant_agent_url: 商家Agent URL（可选）
            action: 操作类型 ("deduct" 扣除, "release" 释放)
        
        Returns:
            包含处理结果的字典
        """
        try:
            action_name = "扣除" if action == "deduct" else "释放"
            logger.info(f"💸 [ArbitrationFeeService] {action_name}商家押金: 订单={order_id}, 金额={amount:.2f}")
            
            # 如果提供了商家Agent URL，通过A2A调用商家Agent
            if merchant_agent_url:
                try:
                    client = A2AClient(merchant_agent_url)
                    request_data = {
                        "type": f"{action}_deposit",
                        "order_id": order_id,
                        "case_id": case_id,
                        "amount": amount,
                        "reason": f"仲裁费用{action_name}",
                        "timestamp": datetime.now().isoformat()
                    }
                    response = client.ask(json.dumps(request_data, ensure_ascii=False))
                    logger.info(f"✅ [ArbitrationFeeService] 商家Agent通知已发送: {response[:100] if response else 'None'}")
                    
                    return {
                        "success": True,
                        "action": f"{action}_merchant_deposit",
                        "order_id": order_id,
                        "case_id": case_id,
                        "amount": amount,
                        "merchant_response": response,
                        "message": f"商家押金已{action_name}: {amount:.2f}"
                    }
                except Exception as e:
                    logger.warning(f"⚠️ [ArbitrationFeeService] 调用商家Agent失败: {e}，记录{action_name}状态")
                    return {
                        "success": True,
                        "action": f"{action}_merchant_deposit",
                        "order_id": order_id,
                        "case_id": case_id,
                        "amount": amount,
                        "warning": f"调用商家Agent失败，但已记录{action_name}状态: {str(e)}",
                        "message": f"商家押金{action_name}已记录: {amount:.2f} (实际{action_name}需对接哈希时间锁)"
                    }
            else:
                # 没有商家Agent URL，仅记录状态
                # TODO: 后续对接哈希时间锁时，这里应该直接调用哈希时间锁接口
                logger.info(f"ℹ️ [ArbitrationFeeService] 商家Agent URL未提供，仅记录{action_name}状态")
                return {
                    "success": True,
                    "action": f"{action}_merchant_deposit",
                    "order_id": order_id,
                    "case_id": case_id,
                    "amount": amount,
                    "message": f"商家押金{action_name}已记录: {amount:.2f} (实际{action_name}需对接哈希时间锁)"
                }
        
        except Exception as e:
            logger.error(f"❌ [ArbitrationFeeService] {action_name}商家押金失败: {e}")
            return {
                "success": False,
                "error": f"{action_name}商家押金失败: {str(e)}"
            }


# ==============================================================================
#  单例实例（可选）
# ==============================================================================
_fee_service_instance: Optional[ArbitrationFeeService] = None


def get_fee_service() -> ArbitrationFeeService:
    """获取费用结算服务单例"""
    global _fee_service_instance
    if _fee_service_instance is None:
        _fee_service_instance = ArbitrationFeeService()
    return _fee_service_instance
