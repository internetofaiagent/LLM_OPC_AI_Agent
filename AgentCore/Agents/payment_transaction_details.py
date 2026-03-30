#!/usr/bin/env python3
"""
统一支付交易详情服务

提供统一的接口来获取支付交易的详细信息，包括：
- 付款人信息
- 收款人信息  
- 交易金额
- 交易时间
- 交易状态
- 区块链交易信息

支持多种支付方式的统一查询。
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# 导入现有支付模块
from .payment_methods import PaymentMethod, PaymentServiceFactory
from .payment_converter import PaymentConverter

# 导入区块链交易查询
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# 日志配置
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PaymentTransactionDetailsService")


class TransactionStatus(Enum):
    """交易状态枚举"""
    PENDING = "pending"          # 待支付
    PROCESSING = "processing"    # 处理中
    COMPLETED = "completed"      # 已完成
    FAILED = "failed"           # 失败
    CANCELLED = "cancelled"      # 已取消
    REFUNDED = "refunded"       # 已退款


@dataclass
class PayerInfo:
    """付款人信息"""
    user_id: str
    user_type: str = "user"  # user, agent, merchant
    payment_method: PaymentMethod = None
    account_info: Dict[str, Any] = None
    name: Optional[str] = None
    email: Optional[str] = None


@dataclass
class PayeeInfo:
    """收款人信息"""
    merchant_id: str
    merchant_type: str = "merchant"  # merchant, agent, user
    payment_method: PaymentMethod = None
    account_info: Dict[str, Any] = None
    name: Optional[str] = None
    business_name: Optional[str] = None


@dataclass
class AmountInfo:
    """金额信息"""
    original_amount: float
    original_currency: str
    settled_amount: float
    settled_currency: str
    exchange_rate: Optional[float] = None
    fee_amount: Optional[float] = None
    fee_currency: Optional[str] = None


@dataclass
class BlockchainTransaction:
    """区块链交易信息"""
    tx_hash: str
    transaction_type: str  # payment, delivery, completed
    status: str
    timestamp: Optional[str] = None
    block_number: Optional[int] = None
    network: str = "IoTeX_testnet"


@dataclass
class PaymentTransactionDetails:
    """完整的支付交易详情"""
    order_id: str
    transaction_id: str
    payer_info: PayerInfo
    payee_info: PayeeInfo
    amount_info: AmountInfo
    transaction_time: str
    status: TransactionStatus
    blockchain_transactions: List[BlockchainTransaction]
    metadata: Dict[str, Any] = None


class PaymentTransactionDetailsService:
    """统一支付交易详情服务"""
    
    def __init__(self):
        """初始化服务"""
        self.converter = PaymentConverter()
        logger.info("✅ [PaymentTransactionDetailsService] 服务初始化完成")
    
    async def get_payment_transaction_details(
        self,
        order_id: str,
        user_payment_method: Optional[str] = None,
        merchant_payment_method: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        获取支付交易详情（统一接口）
        
        Args:
            order_id: 订单ID
            user_payment_method: 用户支付方式（可选，如果不提供会尝试从订单中获取）
            merchant_payment_method: 商家收款方式（可选，如果不提供会尝试从订单中获取）
            
        Returns:
            dict: 包含完整交易详情的字典
        """
        try:
            logger.info(f"🔍 [PaymentTransactionDetailsService] 查询订单 {order_id} 的交易详情")
            
            # 1. 获取订单基本信息
            order_info = await self._get_order_info(order_id)
            if not order_info:
                return {
                    "success": False,
                    "error": f"订单 {order_id} 不存在或无法获取信息",
                    "order_id": order_id
                }
            
            # 2. 解析支付方式
            user_payment = user_payment_method or order_info.get("user_payment_method")
            merchant_payment = merchant_payment_method or order_info.get("merchant_payment_method")
            
            if not user_payment or not merchant_payment:
                return {
                    "success": False,
                    "error": "无法确定支付方式信息",
                    "order_id": order_id,
                    "order_info": order_info
                }
            
            # 转换为枚举
            user_payment_enum = PaymentMethod.from_string(user_payment)
            merchant_payment_enum = PaymentMethod.from_string(merchant_payment)
            
            if not user_payment_enum or not merchant_payment_enum:
                return {
                    "success": False,
                    "error": f"无效的支付方式: user_payment={user_payment}, merchant_payment={merchant_payment}",
                    "order_id": order_id
                }
            
            # 3. 获取各部分信息
            payer_info = await self._get_payer_info(order_id, user_payment_enum, order_info)
            payee_info = await self._get_payee_info(order_id, merchant_payment_enum, order_info)
            amount_info = await self._get_amount_info(order_id, user_payment_enum, merchant_payment_enum, order_info)
            transaction_time = order_info.get("created_at", datetime.now().isoformat())
            status = self._parse_transaction_status(order_info.get("status", "pending"))
            blockchain_transactions = await self._get_blockchain_transactions(order_id)
            
            # 4. 构建完整交易详情
            transaction_details = PaymentTransactionDetails(
                order_id=order_id,
                transaction_id=order_info.get("transaction_id", f"TX_{order_id}"),
                payer_info=payer_info,
                payee_info=payee_info,
                amount_info=amount_info,
                transaction_time=transaction_time,
                status=status,
                blockchain_transactions=blockchain_transactions,
                metadata=order_info.get("metadata", {})
            )
            
            # 5. 转换为字典返回
            result = {
                "success": True,
                "order_id": order_id,
                "transaction_details": self._transaction_details_to_dict(transaction_details),
                "conversion_info": self.converter.check_conversion_needed(user_payment_enum, merchant_payment_enum)
            }
            
            logger.info(f"✅ [PaymentTransactionDetailsService] 成功获取订单 {order_id} 的交易详情")
            return result
            
        except Exception as e:
            logger.error(f"❌ [PaymentTransactionDetailsService] 获取订单 {order_id} 交易详情失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "order_id": order_id
            }
    
    async def _get_order_info(self, order_id: str) -> Optional[Dict[str, Any]]:
        """获取订单基本信息"""
        try:
            # 这里应该调用实际的订单查询接口
            # 目前使用模拟数据，实际应该从数据库或订单服务获取
            
            # 尝试从现有的订单查询函数获取
            try:
                from app import query_order_from_merchant_agent
                order_data = query_order_from_merchant_agent(order_id)
                if order_data:
                    return order_data
            except ImportError:
                logger.warning("⚠️ 无法导入 query_order_from_merchant_agent，使用模拟数据")
            
            # 模拟订单数据（实际应该从数据库获取）
            return {
                "order_id": order_id,
                "user_id": f"user_{order_id[:8]}",
                "merchant_id": f"merchant_{order_id[:8]}",
                "user_payment_method": "alipay",  # 应该从实际订单获取
                "merchant_payment_method": "wechat_pay",  # 应该从实际订单获取
                "amount": 100.0,
                "currency": "USD",
                "status": "completed",
                "created_at": datetime.now().isoformat(),
                "paid_at": datetime.now().isoformat(),
                "metadata": {
                    "product_name": "测试商品",
                    "quantity": 1
                }
            }
            
        except Exception as e:
            logger.error(f"❌ 获取订单 {order_id} 信息失败: {e}")
            return None
    
    async def _get_payer_info(
        self,
        order_id: str,
        payment_method: PaymentMethod,
        order_info: Dict[str, Any]
    ) -> PayerInfo:
        """获取付款人信息"""
        try:
            # 从订单信息获取基本用户信息
            user_id = order_info.get("user_id", f"user_{order_id[:8]}")
            
            # 根据支付方式获取账户信息
            account_info = await self._get_payment_account_info(payment_method, "payer", order_id)
            
            return PayerInfo(
                user_id=user_id,
                user_type="user",
                payment_method=payment_method,
                account_info=account_info,
                name=order_info.get("user_name"),
                email=order_info.get("user_email")
            )
            
        except Exception as e:
            logger.error(f"❌ 获取付款人信息失败: {e}")
            return PayerInfo(
                user_id=f"user_{order_id[:8]}",
                payment_method=payment_method
            )
    
    async def _get_payee_info(
        self,
        order_id: str,
        payment_method: PaymentMethod,
        order_info: Dict[str, Any]
    ) -> PayeeInfo:
        """获取收款人信息"""
        try:
            # 从订单信息获取基本商户信息
            merchant_id = order_info.get("merchant_id", f"merchant_{order_id[:8]}")
            
            # 根据支付方式获取账户信息
            account_info = await self._get_payment_account_info(payment_method, "payee", order_id)
            
            return PayeeInfo(
                merchant_id=merchant_id,
                merchant_type="merchant",
                payment_method=payment_method,
                account_info=account_info,
                name=order_info.get("merchant_name"),
                business_name=order_info.get("business_name")
            )
            
        except Exception as e:
            logger.error(f"❌ 获取收款人信息失败: {e}")
            return PayeeInfo(
                merchant_id=f"merchant_{order_id[:8]}",
                payment_method=payment_method
            )
    
    async def _get_payment_account_info(
        self,
        payment_method: PaymentMethod,
        account_type: str,
        order_id: str
    ) -> Dict[str, Any]:
        """获取支付账户信息"""
        try:
            # 根据支付方式查询具体的账户信息
            if payment_method == PaymentMethod.ALIPAY:
                return await self._get_alipay_account_info(account_type, order_id)
            elif payment_method == PaymentMethod.WECHAT_PAY:
                return await self._get_wechat_pay_account_info(account_type, order_id)
            elif payment_method == PaymentMethod.PAYPAL:
                return await self._get_paypal_account_info(account_type, order_id)
            elif payment_method == PaymentMethod.CRYPTO_STABLECOIN:
                return await self._get_crypto_account_info(account_type, order_id)
            else:
                return {}
                
        except Exception as e:
            logger.error(f"❌ 获取 {payment_method.value} 账户信息失败: {e}")
            return {}
    
    async def _get_alipay_account_info(self, account_type: str, order_id: str) -> Dict[str, Any]:
        """获取支付宝账户信息"""
        # 模拟支付宝账户信息
        if account_type == "payer":
            return {
                "alipay_user_id": f"2088{order_id[:10]}",
                "alipay_account": f"user{order_id[:6]}@example.com",
                "real_name": "张三",
                "verification_status": "verified"
            }
        else:
            return {
                "alipay_merchant_id": f"2088{order_id[:10]}",
                "alipay_account": f"merchant{order_id[:6]}@example.com",
                "store_name": "测试商店",
                "verification_status": "verified"
            }
    
    async def _get_wechat_pay_account_info(self, account_type: str, order_id: str) -> Dict[str, Any]:
        """获取微信支付账户信息"""
        # 模拟微信支付账户信息
        if account_type == "payer":
            return {
                "wechat_openid": f"wx_{order_id[:12]}",
                "wechat_nickname": "微信用户",
                "verification_status": "verified"
            }
        else:
            return {
                "wechat_mchid": f"mch_{order_id[:10]}",
                "store_name": "测试商店",
                "verification_status": "verified"
            }
    
    async def _get_paypal_account_info(self, account_type: str, order_id: str) -> Dict[str, Any]:
        """获取PayPal账户信息"""
        # 模拟PayPal账户信息
        if account_type == "payer":
            return {
                "paypal_account_id": f"paypal_{order_id[:8]}",
                "paypal_email": f"user{order_id[:6]}@paypal.com",
                "account_status": "verified"
            }
        else:
            return {
                "paypal_merchant_id": f"merchant_{order_id[:8]}",
                "paypal_email": f"merchant{order_id[:6]}@paypal.com",
                "business_name": "测试商店",
                "account_status": "verified"
            }
    
    async def _get_crypto_account_info(self, account_type: str, order_id: str) -> Dict[str, Any]:
        """获取加密货币账户信息"""
        # 模拟加密货币账户信息
        if account_type == "payer":
            return {
                "wallet_address": f"0x{order_id[:16]}",
                "network": "IoTeX_testnet",
                "wallet_type": "metamask"
            }
        else:
            return {
                "wallet_address": f"0x{order_id[16:32]}",
                "network": "IoTeX_testnet",
                "wallet_type": "merchant_wallet"
            }
    
    async def _get_amount_info(
        self,
        order_id: str,
        user_payment: PaymentMethod,
        merchant_payment: PaymentMethod,
        order_info: Dict[str, Any]
    ) -> AmountInfo:
        """获取金额信息"""
        try:
            original_amount = order_info.get("amount", 0.0)
            original_currency = order_info.get("currency", "USD")
            
            # 如果需要转换，计算汇率和最终金额
            conversion_info = self.converter.check_conversion_needed(user_payment, merchant_payment)
            
            if conversion_info["needs_conversion"]:
                # 模拟汇率转换（实际应该调用汇率API）
                if original_currency == "USD":
                    settled_amount = original_amount * 7.26  # USD to CNY
                    settled_currency = "CNY"
                    exchange_rate = 7.26
                else:
                    settled_amount = original_amount
                    settled_currency = original_currency
                    exchange_rate = 1.0
            else:
                settled_amount = original_amount
                settled_currency = original_currency
                exchange_rate = 1.0
            
            return AmountInfo(
                original_amount=original_amount,
                original_currency=original_currency,
                settled_amount=settled_amount,
                settled_currency=settled_currency,
                exchange_rate=exchange_rate,
                fee_amount=original_amount * 0.01,  # 1% 手续费
                fee_currency=settled_currency
            )
            
        except Exception as e:
            logger.error(f"❌ 获取金额信息失败: {e}")
            return AmountInfo(
                original_amount=0.0,
                original_currency="USD",
                settled_amount=0.0,
                settled_currency="USD"
            )
    
    def _parse_transaction_status(self, status_str: str) -> TransactionStatus:
        """解析交易状态"""
        status_mapping = {
            "pending": TransactionStatus.PENDING,
            "processing": TransactionStatus.PROCESSING,
            "completed": TransactionStatus.COMPLETED,
            "success": TransactionStatus.COMPLETED,
            "failed": TransactionStatus.FAILED,
            "cancelled": TransactionStatus.CANCELLED,
            "refunded": TransactionStatus.REFUNDED
        }
        return status_mapping.get(status_str.lower(), TransactionStatus.PENDING)
    
    async def _get_blockchain_transactions(self, order_id: str) -> List[BlockchainTransaction]:
        """获取区块链交易信息"""
        try:
            # 尝试从现有的区块链交易查询函数获取
            try:
                from app import get_blockchain_transactions
                tx_list = get_blockchain_transactions(order_id)
                
                blockchain_transactions = []
                for tx in tx_list:
                    blockchain_transactions.append(BlockchainTransaction(
                        tx_hash=tx["tx_hash"],
                        transaction_type=tx["transaction_type"],
                        status=tx["status"],
                        timestamp=tx.get("timestamp"),
                        block_number=tx.get("block_number"),
                        network=tx.get("network", "IoTeX_testnet")
                    ))
                
                return blockchain_transactions
                
            except ImportError:
                logger.warning("⚠️ 无法导入 get_blockchain_transactions，返回空列表")
                return []
                
        except Exception as e:
            logger.error(f"❌ 获取区块链交易信息失败: {e}")
            return []
    
    def _transaction_details_to_dict(self, details: PaymentTransactionDetails) -> Dict[str, Any]:
        """将交易详情对象转换为字典"""
        return {
            "order_id": details.order_id,
            "transaction_id": details.transaction_id,
            "payer_info": {
                "user_id": details.payer_info.user_id,
                "user_type": details.payer_info.user_type,
                "payment_method": details.payer_info.payment_method.value if details.payer_info.payment_method else None,
                "account_info": details.payer_info.account_info or {},
                "name": details.payer_info.name,
                "email": details.payer_info.email
            },
            "payee_info": {
                "merchant_id": details.payee_info.merchant_id,
                "merchant_type": details.payee_info.merchant_type,
                "payment_method": details.payee_info.payment_method.value if details.payee_info.payment_method else None,
                "account_info": details.payee_info.account_info or {},
                "name": details.payee_info.name,
                "business_name": details.payee_info.business_name
            },
            "amount_info": {
                "original_amount": details.amount_info.original_amount,
                "original_currency": details.amount_info.original_currency,
                "settled_amount": details.amount_info.settled_amount,
                "settled_currency": details.amount_info.settled_currency,
                "exchange_rate": details.amount_info.exchange_rate,
                "fee_amount": details.amount_info.fee_amount,
                "fee_currency": details.amount_info.fee_currency
            },
            "transaction_time": details.transaction_time,
            "status": details.status.value,
            "blockchain_transactions": [
                {
                    "tx_hash": tx.tx_hash,
                    "transaction_type": tx.transaction_type,
                    "status": tx.status,
                    "timestamp": tx.timestamp,
                    "block_number": tx.block_number,
                    "network": tx.network
                }
                for tx in details.blockchain_transactions
            ],
            "metadata": details.metadata or {}
        }


# 创建全局服务实例
payment_transactionDetailsService = PaymentTransactionDetailsService()


# 便捷函数
async def get_payment_transaction_details(
    order_id: str,
    user_payment_method: Optional[str] = None,
    merchant_payment_method: Optional[str] = None
) -> Dict[str, Any]:
    """
    获取支付交易详情的便捷函数
    
    Args:
        order_id: 订单ID
        user_payment_method: 用户支付方式（可选）
        merchant_payment_method: 商家收款方式（可选）
        
    Returns:
        dict: 包含完整交易详情的字典
    """
    return await payment_transactionDetailsService.get_payment_transaction_details(
        order_id, user_payment_method, merchant_payment_method
    )
