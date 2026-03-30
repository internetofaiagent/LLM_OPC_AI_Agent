#!/usr/bin/env python3
"""
增强版商家Agent - 集成动态谈判博弈算法
根据成本、生产计划和盈利目标进行智能报价和谈判
"""

import logging
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

from .negotiation_game import (
    NegotiationGame,
    MerchantFactors,
    NegotiationStatus,
    NegotiationOffer
)

logger = logging.getLogger("MerchantAgentNegotiation")

class MerchantAgentNegotiation:
    """支持谈判博弈的商家Agent"""
    
    def __init__(self, merchant_id: str):
        """
        初始化商家Agent
        
        Args:
            merchant_id: 商家ID
        """
        self.merchant_id = merchant_id
        self.negotiation_game = NegotiationGame()
        self.merchant_factors = MerchantFactors()  # 默认商家因素
        logger.info(f"✅ MerchantAgentNegotiation initialized for merchant: {merchant_id}")
    
    def load_merchant_factors(self, factors_data: Dict[str, Any]) -> None:
        """
        加载商家因素数据
        
        Args:
            factors_data: 商家因素数据字典
        """
        # 将字典数据转换为MerchantFactors对象
        for key, value in factors_data.items():
            if hasattr(self.merchant_factors, key):
                setattr(self.merchant_factors, key, value)
        
        logger.info(f"✅ 商家因素已加载: {len(factors_data)} 个因素")
    
    def load_merchant_factors_from_file(self, file_path: str) -> None:
        """
        从文件加载商家因素
        
        Args:
            file_path: 文件路径
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                factors_data = json.load(f)
            self.load_merchant_factors(factors_data)
        except Exception as e:
            logger.error(f"❌ 加载商家因素文件失败: {e}")
            raise
    
    async def respond_to_negotiation_request(
        self,
        session_id: str,
        product_id: str,
        product_name: str,
        base_price: float,
        user_initial_price: float,
        user_factors_data: Optional[Dict[str, Any]] = None,
        product_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        响应谈判请求
        
        Args:
            session_id: 会话ID
            product_id: 商品ID
            product_name: 商品名称
            base_price: 基础价格
            user_initial_price: 用户初始报价
            user_factors_data: 用户因素数据（可选）
            product_info: 商品信息（可选）
            
        Returns:
            谈判结果
        """
        # 从用户因素数据创建UserFactors对象
        from .negotiation_game import UserFactors
        user_factors = UserFactors()
        if user_factors_data:
            for key, value in user_factors_data.items():
                if hasattr(user_factors, key):
                    setattr(user_factors, key, value)
        
        if product_info is None:
            product_info = {}
        
        # 计算商家可接受的最低价格
        merchant_min_price = self.negotiation_game.calculate_merchant_acceptable_price(
            base_price=base_price,
            merchant_factors=self.merchant_factors,
            product_info=product_info
        )
        
        # 如果用户初始报价已经高于商家最低价格，可以直接接受
        if user_initial_price >= merchant_min_price:
            logger.info(f"✅ 用户报价 {user_initial_price:.2f} 已满足商家最低要求 {merchant_min_price:.2f}，直接接受")
            return {
                "success": True,
                "status": "agreed",
                "session_id": session_id,
                "agreed_price": user_initial_price,
                "rounds": 0,
                "message": "商家直接接受用户报价"
            }
        
        # 需要谈判，创建或获取谈判会话
        session = self.negotiation_game.get_session(session_id)
        
        if not session:
            # 创建新会话
            session = self.negotiation_game.initiate_negotiation(
                session_id=session_id,
                product_id=product_id,
                product_name=product_name,
                base_price=base_price,
                user_factors=user_factors,
                merchant_factors=self.merchant_factors,
                product_info=product_info
            )
        
        # 商家提出初始报价
        merchant_initial_price = max(merchant_min_price, base_price * 0.9)  # 至少是基础价格的90%
        
        success, offer, message = self.negotiation_game.make_offer(
            session_id=session_id,
            party="merchant",
            price=merchant_initial_price,
            reasoning=f"基于成本 {self.merchant_factors.base_cost:.2f}、最低利润率 {self.merchant_factors.minimum_profit_margin*100:.1f}% 计算的报价",
            is_final=False
        )
        
        if not success:
            return {
                "success": False,
                "error": message
            }
        
        logger.info(f"✅ 商家提出初始报价: {merchant_initial_price:.2f}")
        
        # 执行谈判
        result = await self._execute_negotiation(session_id, max_rounds=10)
        
        return result
    
    async def _execute_negotiation(
        self,
        session_id: str,
        max_rounds: int = 10
    ) -> Dict[str, Any]:
        """
        执行谈判过程
        
        Args:
            session_id: 会话ID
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
            
            if next_party == "merchant":
                # 商家需要提出新报价
                new_price = await self._calculate_next_merchant_offer(
                    session, suggested_price
                )
                
                success, offer, message = self.negotiation_game.make_offer(
                    session_id=session_id,
                    party="merchant",
                    price=new_price,
                    reasoning=(
                        "基于谈判进展和库存情况调整的报价，"
                        f"当前剩余库存: {getattr(self.merchant_factors, 'current_remaining_inventory', 0) or self.merchant_factors.current_inventory}"
                    ),
                    is_final=(round_count >= max_rounds - 1)
                )
                
                if not success:
                    return {
                        "success": False,
                        "error": message
                    }
            
            # 短暂延迟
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
            "last_merchant_price": session.offers[-1].price if session.offers else None
        }
    
    async def _calculate_next_merchant_offer(
        self,
        session,
        suggested_price: Optional[float]
    ) -> float:
        """
        计算商家下一轮报价
        
        Args:
            session: 谈判会话
            suggested_price: 建议价格
            
        Returns:
            新报价
        """
        # 计算最低可接受价格
        min_acceptable = self.negotiation_game.calculate_merchant_acceptable_price(
            base_price=session.initial_merchant_price,
            merchant_factors=self.merchant_factors,
            product_info={}
        )
        
        if suggested_price:
            # 如果有建议价格，在建议价格和最低可接受价格之间选择
            new_price = max(suggested_price, min_acceptable)
        else:
            # 基于当前情况计算新报价
            last_offer = session.offers[-1] if session.offers else None
            
            if last_offer and last_offer.party == "user":
                # 用户报价，商家需要回应
                # 商家愿意在最低价格和用户报价之间取中间值
                new_price = max(
                    (min_acceptable + last_offer.price) / 2,
                    min_acceptable
                )
            else:
                # 稍微降低报价（让步）
                last_merchant_offer = None
                for offer in reversed(session.offers):
                    if offer.party == "merchant":
                        last_merchant_offer = offer
                        break
                
                if last_merchant_offer:
                    # 最多降低5%
                    new_price = max(
                        last_merchant_offer.price * 0.95,
                        min_acceptable
                    )
                else:
                    new_price = min_acceptable
        
        # 考虑库存压力（库存越多，越愿意降价）
        remaining_inventory = int(getattr(self.merchant_factors, "current_remaining_inventory", 0) or 0)
        if remaining_inventory <= 0:
            remaining_inventory = int(getattr(self.merchant_factors, "current_inventory", 0) or 0)
        
        if remaining_inventory > 0:
            inventory_pressure = min(
                remaining_inventory / max(self.merchant_factors.production_capacity, 1),
                1.0
            )
            # 库存压力大时，可以进一步降价（最多10%）
            discount = 1.0 - inventory_pressure * 0.1
            new_price = max(new_price * discount, min_acceptable)
        
        # 考虑市场需求（需求低时，更愿意降价）
        if self.merchant_factors.market_demand < 0.5:
            new_price = max(new_price * 0.98, min_acceptable)
        
        return new_price
    
    def get_merchant_acceptable_price(
        self,
        base_price: float,
        product_info: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        计算商家可接受的最低价格（不进行谈判）
        
        Args:
            base_price: 基础价格
            product_info: 商品信息
            
        Returns:
            商家可接受的最低价格
        """
        if product_info is None:
            product_info = {}
        
        return self.negotiation_game.calculate_merchant_acceptable_price(
            base_price=base_price,
            merchant_factors=self.merchant_factors,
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
        revenue_difference = negotiated_price - fixed_price
        revenue_percentage = (revenue_difference / fixed_price * 100) if fixed_price > 0 else 0
        
        return {
            "fixed_price": fixed_price,
            "negotiated_price": negotiated_price,
            "revenue_difference": revenue_difference,
            "revenue_percentage": revenue_percentage,
            "better_option": "negotiation" if revenue_difference > 0 else "fixed_price",
            "improvement": abs(revenue_percentage)
        }
    
    def update_inventory(self, quantity: int) -> None:
        """
        更新库存
        
        Args:
            quantity: 库存变化量（正数表示增加，负数表示减少）
        """
        # 优先更新新字段 current_remaining_inventory；同时维护旧字段 current_inventory 兼容
        if hasattr(self.merchant_factors, "current_remaining_inventory"):
            self.merchant_factors.current_remaining_inventory += quantity
            self.merchant_factors.current_inventory = self.merchant_factors.current_remaining_inventory
            logger.info(f"📦 库存已更新: {self.merchant_factors.current_remaining_inventory}")
        else:
            self.merchant_factors.current_inventory += quantity
            logger.info(f"📦 库存已更新: {self.merchant_factors.current_inventory}")
    
    def update_market_demand(self, demand: float) -> None:
        """
        更新市场需求
        
        Args:
            demand: 市场需求（0-1）
        """
        self.merchant_factors.market_demand = max(0.0, min(1.0, demand))
        logger.info(f"📊 市场需求已更新: {self.merchant_factors.market_demand:.2f}")
