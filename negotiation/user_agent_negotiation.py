#!/usr/bin/env python3
"""
增强版用户Agent - 集成动态谈判博弈算法
根据92个用户因素进行智能出价和谈判
"""

import logging
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

from .negotiation_game import (
    NegotiationGame,
    UserFactors,
    NegotiationStatus,
    NegotiationOffer
)

logger = logging.getLogger("UserAgentNegotiation")

class UserAgentNegotiation:
    """支持谈判博弈的用户Agent"""
    
    def __init__(self, user_id: str):
        """
        初始化用户Agent
        
        Args:
            user_id: 用户ID
        """
        self.user_id = user_id
        self.negotiation_game = NegotiationGame()
        self.user_factors = UserFactors()  # 默认用户因素
        logger.info(f"✅ UserAgentNegotiation initialized for user: {user_id}")
    
    def load_user_factors(self, factors_data: Dict[str, Any]) -> None:
        """
        加载用户因素数据
        
        Args:
            factors_data: 用户因素数据字典
        """
        # 将字典数据转换为UserFactors对象
        for key, value in factors_data.items():
            if hasattr(self.user_factors, key):
                setattr(self.user_factors, key, value)
        
        logger.info(f"✅ 用户因素已加载: {len(factors_data)} 个因素")
    
    def load_user_factors_from_file(self, file_path: str) -> None:
        """
        从文件加载用户因素
        
        Args:
            file_path: 文件路径
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                factors_data = json.load(f)
            self.load_user_factors(factors_data)
        except Exception as e:
            logger.error(f"❌ 加载用户因素文件失败: {e}")
            raise
    
    async def initiate_purchase_negotiation(
        self,
        product_id: str,
        product_name: str,
        base_price: float,
        merchant_agent_url: Optional[str] = None,
        product_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        发起购买谈判
        
        Args:
            product_id: 商品ID
            product_name: 商品名称
            base_price: 基础价格
            merchant_agent_url: 商家Agent URL（可选）
            product_info: 商品信息（可选）
            
        Returns:
            谈判结果
        """
        # 生成会话ID
        session_id = f"NEGO_{self.user_id}_{uuid.uuid4().hex[:8]}"
        
        # 从商家获取商家因素（如果可能）
        merchant_factors = await self._get_merchant_factors(
            merchant_agent_url, product_id
        ) if merchant_agent_url else None
        
        if merchant_factors is None:
            # 使用默认商家因素
            from .negotiation_game import MerchantFactors
            merchant_factors = MerchantFactors(
                base_cost=base_price * 0.6,
                production_cost=base_price * 0.1,
                operational_cost=base_price * 0.05,
                minimum_profit_margin=0.15,
                target_profit_margin=0.25
            )
        
        # 发起谈判
        session = self.negotiation_game.initiate_negotiation(
            session_id=session_id,
            product_id=product_id,
            product_name=product_name,
            base_price=base_price,
            user_factors=self.user_factors,
            merchant_factors=merchant_factors,
            product_info=product_info
        )
        
        logger.info(f"✅ 谈判已发起: {session_id}, 用户初始报价: {session.initial_user_price:.2f}")
        
        # 执行谈判
        result = await self._execute_negotiation(session_id, merchant_agent_url)
        
        return result
    
    async def _execute_negotiation(
        self,
        session_id: str,
        merchant_agent_url: Optional[str] = None,
        max_rounds: int = 10
    ) -> Dict[str, Any]:
        """
        执行谈判过程
        
        Args:
            session_id: 会话ID
            merchant_agent_url: 商家Agent URL
            max_rounds: 最大轮次
            
        Returns:
            谈判结果
        """
        session = self.negotiation_game.get_session(session_id)
        if not session:
            return {
                "success": False,
                "error": "谈判会话不存在"
            }
        
        round_count = 0
        
        while round_count < max_rounds and session.status == NegotiationStatus.IN_PROGRESS:
            round_count += 1
            logger.info(f"🔄 谈判轮次 {round_count}/{max_rounds}")
            
            # 执行一轮谈判
            round_result = self.negotiation_game.negotiate_round(session_id)
            
            if round_result.get("status") == "agreed":
                # 达成协议
                logger.info(f"✅ 谈判成功，达成协议价格: {round_result.get('agreed_price'):.2f}")
                return {
                    "success": True,
                    "status": "agreed",
                    "session_id": session_id,
                    "agreed_price": round_result.get("agreed_price"),
                    "rounds": round_count,
                    "message": round_result.get("message")
                }
            
            # 如果未达成协议，继续下一轮
            next_party = round_result.get("next_party")
            suggested_price = round_result.get("suggested_price")
            
            if next_party == "user":
                # 用户需要提出新报价
                new_price = await self._calculate_next_user_offer(
                    session, suggested_price
                )
                
                success, offer, message = self.negotiation_game.make_offer(
                    session_id=session_id,
                    party="user",
                    price=new_price,
                    reasoning=f"基于谈判进展调整的报价，考虑用户因素和当前市场情况",
                    is_final=(round_count >= max_rounds - 1)
                )
                
                if not success:
                    return {
                        "success": False,
                        "error": message
                    }
                
                # 如果提供了商家Agent URL，通知商家
                if merchant_agent_url:
                    await self._notify_merchant_offer(
                        merchant_agent_url, session_id, offer
                    )
            
            elif next_party == "merchant" and merchant_agent_url:
                # 等待商家回应（在实际实现中，这里应该通过A2A协议与商家Agent通信）
                # 暂时使用模拟
                await asyncio.sleep(0.5)  # 模拟等待
            
            # 短暂延迟，避免过快
            await asyncio.sleep(0.1)
        
        # 谈判超时或失败
        if session.status == NegotiationStatus.IN_PROGRESS:
            session.status = NegotiationStatus.TIMEOUT
        
        return {
            "success": False,
            "status": session.status.value,
            "session_id": session_id,
            "rounds": round_count,
            "message": "谈判未能在规定轮次内达成协议",
            "last_user_price": session.offers[-1].price if session.offers else None
        }
    
    async def _calculate_next_user_offer(
        self,
        session,
        suggested_price: Optional[float]
    ) -> float:
        """
        计算用户下一轮报价
        
        Args:
            session: 谈判会话
            suggested_price: 建议价格
            
        Returns:
            新报价
        """
        if suggested_price:
            # 如果有建议价格，在建议价格和当前最高报价之间选择
            last_user_offer = None
            for offer in reversed(session.offers):
                if offer.party == "user":
                    last_user_offer = offer
                    break
            
            if last_user_offer:
                # 稍微提高报价（让步）
                new_price = min(
                    suggested_price,
                    last_user_offer.price * 1.05  # 最多提高5%
                )
            else:
                new_price = suggested_price
        else:
            # 基于用户因素计算新报价
            last_offer = session.offers[-1] if session.offers else None
            
            if last_offer and last_offer.party == "merchant":
                # 商家报价，用户需要回应
                # 用户愿意在初始价格和商家报价之间取中间值
                new_price = (session.initial_user_price + last_offer.price) / 2
            else:
                # 保持或稍微提高报价
                new_price = session.initial_user_price * 1.02
        
        # 确保不超过用户最大支付能力
        max_affordable = (
            self.user_factors.user_cash_balance +
            self.user_factors.user_available_credit_limit * 0.3
        )
        new_price = min(new_price, max_affordable)
        
        return new_price
    
    async def _get_merchant_factors(
        self,
        merchant_agent_url: str,
        product_id: str
    ) -> Optional[Any]:
        """
        从商家Agent获取商家因素
        
        Args:
            merchant_agent_url: 商家Agent URL
            product_id: 商品ID
            
        Returns:
            商家因素对象
        """
        # TODO: 实现与商家Agent的A2A通信
        # 这里暂时返回None，使用默认因素
        return None
    
    async def _notify_merchant_offer(
        self,
        merchant_agent_url: str,
        session_id: str,
        offer: NegotiationOffer
    ) -> None:
        """
        通知商家Agent用户报价
        
        Args:
            merchant_agent_url: 商家Agent URL
            session_id: 会话ID
            offer: 报价对象
        """
        # TODO: 实现与商家Agent的A2A通信
        logger.info(f"📤 通知商家Agent用户报价: {offer.price:.2f}")
    
    def get_user_willingness_price(
        self,
        base_price: float,
        product_info: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        计算用户愿意支付的价格（不进行谈判）
        
        Args:
            base_price: 基础价格
            product_info: 商品信息
            
        Returns:
            用户愿意支付的价格
        """
        if product_info is None:
            product_info = {}
        
        return self.negotiation_game.calculate_user_willingness_price(
            base_price=base_price,
            user_factors=self.user_factors,
            product_info=product_info
        )
    
    def compare_with_fixed_price(
        self,
        fixed_price: float,
        negotiated_price: float
    ) -> Dict[str, Any]:
        """
        比较固定价格和谈判价格的优劣
        
        Args:
            fixed_price: 固定价格（一口价）
            negotiated_price: 谈判价格
            
        Returns:
            比较结果
        """
        savings = fixed_price - negotiated_price
        savings_percentage = (savings / fixed_price * 100) if fixed_price > 0 else 0
        
        return {
            "fixed_price": fixed_price,
            "negotiated_price": negotiated_price,
            "savings": savings,
            "savings_percentage": savings_percentage,
            "better_option": "negotiation" if savings > 0 else "fixed_price",
            "improvement": abs(savings_percentage)
        }
