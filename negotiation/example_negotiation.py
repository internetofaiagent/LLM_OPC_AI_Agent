#!/usr/bin/env python3
"""
谈判博弈算法使用示例
演示用户agent和商家agent如何进行动态谈判
"""

import asyncio
import json
import logging
from .negotiation_game import UserFactors, MerchantFactors
from .user_agent_negotiation import UserAgentNegotiation
from .merchant_agent_negotiation import MerchantAgentNegotiation

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def example_airline_ticket_negotiation():
    """机票购买谈判示例"""
    
    print("=" * 80)
    print("机票购买动态谈判博弈示例")
    print("=" * 80)
    print()
    
    # 1. 初始化用户Agent
    user_id = "user_001"
    user_agent = UserAgentNegotiation(user_id)
    
    # 2. 设置用户因素（以机票为例）
    user_factors = UserFactors(
        # A. 个人财务与支付能力
        user_cash_balance=5000.0,
        user_available_credit_limit=10000.0,
        credit_card_cashback=0.02,  # 2%返现
        
        # B. 时间可用性与紧迫感
        user_time_to_planned_trip_days=7,  # 7天后出行
        user_trip_urgency_level=0.8,  # 较紧急
        user_departure_time_flexibility_hours=2.0,  # 2小时灵活性
        user_personal_schedule_conflict_index=0.3,  # 30%冲突
        
        # C. 购买意图与决策阶段
        user_current_purchase_intent_score=0.9,  # 购买意愿很强
        user_decision_stage="deciding",  # 决策阶段
        
        # D. 个人偏好与价值判断
        user_comfort_preference_score=0.7,  # 偏好舒适
        user_risk_aversion_score=0.6,  # 中等风险规避
        user_refund_flexibility_importance=0.8,  # 重视退改灵活性
        user_value_of_time_score=0.6,  # 时间价值中等
        
        # E. 情绪、健康与认知状态
        user_current_mood_score=0.7,  # 心情较好
        user_stress_level_today=0.4,  # 压力中等
        
        # F. 个人身份与文件状态
        user_passport_validity_sufficient_flag=True,
        user_visa_ready_flag=True,
        user_travel_insurance_active_flag=True,
        
        # J. 情境动机与偏好权重
        user_current_trip_purpose_score=0.9,  # 出行目的很重要
        user_cancel_tolerance_level=0.2,  # 低取消容忍度
        user_wait_for_deal_patience=0.3,  # 耐心度低（不想等）
        user_instant_gratification_tendency=0.7  # 倾向即时满足
    )
    
    user_agent.user_factors = user_factors
    
    # 3. 初始化商家Agent
    merchant_id = "airline_001"
    merchant_agent = MerchantAgentNegotiation(merchant_id)
    
    # 4. 设置商家因素（以航空公司为例）
    merchant_factors = MerchantFactors(
        # 成本因素
        base_cost=300.0,  # 基础成本
        production_cost=50.0,  # 运营成本
        operational_cost=30.0,  # 运营成本
        logistics_cost=20.0,  # 物流成本
        service_cost=10.0,  # 服务成本
        
        # 生产计划因素
        production_capacity=200,  # 航班容量
        current_inventory=150,  # 当前剩余座位
        inventory_turnover_rate=0.8,  # 库存周转率
        seasonal_demand=0.7,  # 季节性需求
        demand_forecast=0.6,  # 需求预测
        
        # 盈利目标因素
        target_profit_margin=0.25,  # 目标利润率25%
        minimum_profit_margin=0.15,  # 最低利润率15%
        
        # 市场因素
        market_demand=0.6,  # 市场需求60%
        competitor_prices=[450.0, 480.0, 500.0],  # 竞争对手价格
        market_position="medium"  # 市场定位中等
    )
    
    merchant_agent.merchant_factors = merchant_factors
    
    # 5. 商品信息
    product_id = "flight_001"
    product_name = "北京-上海 经济舱机票"
    base_price = 500.0  # 基础价格500元
    
    print(f"📋 商品信息:")
    print(f"   商品名称: {product_name}")
    print(f"   基础价格: {base_price:.2f} 元")
    print()
    
    print(f"👤 用户信息:")
    print(f"   现金余额: {user_factors.user_cash_balance:.2f} 元")
    print(f"   可用信用额度: {user_factors.user_available_credit_limit:.2f} 元")
    print(f"   出行紧迫度: {user_factors.user_trip_urgency_level:.1%}")
    print(f"   购买意愿: {user_factors.user_current_purchase_intent_score:.1%}")
    print()
    
    print(f"🏪 商家信息:")
    print(f"   基础成本: {merchant_factors.base_cost:.2f} 元")
    print(f"   当前库存: {merchant_factors.current_inventory} 座位")
    print(f"   目标利润率: {merchant_factors.target_profit_margin:.1%}")
    print(f"   最低利润率: {merchant_factors.minimum_profit_margin:.1%}")
    print()
    
    # 6. 计算不谈判情况下的价格
    print("=" * 80)
    print("📊 价格分析（不谈判 - 一口价）")
    print("=" * 80)
    
    user_willingness_no_negotiation = user_agent.get_user_willingness_price(
        base_price=base_price,
        product_info={"requires_passport": True}
    )
    
    merchant_acceptable_no_negotiation = merchant_agent.get_merchant_acceptable_price(
        base_price=base_price,
        product_info={}
    )
    
    print(f"用户愿意支付的价格: {user_willingness_no_negotiation:.2f} 元")
    print(f"商家可接受的最低价格: {merchant_acceptable_no_negotiation:.2f} 元")
    
    if user_willingness_no_negotiation >= merchant_acceptable_no_negotiation:
        fixed_price = (user_willingness_no_negotiation + merchant_acceptable_no_negotiation) / 2
        print(f"✅ 可以达成交易，建议一口价: {fixed_price:.2f} 元")
    else:
        print(f"❌ 价格差距过大，无法达成交易")
        print(f"   价格差距: {merchant_acceptable_no_negotiation - user_willingness_no_negotiation:.2f} 元")
    print()
    
    # 7. 执行谈判
    print("=" * 80)
    print("🤝 开始动态谈判博弈")
    print("=" * 80)
    print()
    
    # 用户发起谈判
    negotiation_result = await user_agent.initiate_purchase_negotiation(
        product_id=product_id,
        product_name=product_name,
        base_price=base_price,
        merchant_agent_url=None,  # 这里不使用A2A，直接模拟
        product_info={"requires_passport": True}
    )
    
    # 商家响应谈判（模拟）
    if negotiation_result.get("status") != "agreed":
        # 获取谈判会话
        session_id = negotiation_result.get("session_id")
        if session_id:
            # 将UserFactors转换为字典
            user_factors_dict = {}
            for key, value in user_factors.__dict__.items():
                if not key.startswith('_'):
                    user_factors_dict[key] = value
            
            merchant_result = await merchant_agent.respond_to_negotiation_request(
                session_id=session_id,
                product_id=product_id,
                product_name=product_name,
                base_price=base_price,
                user_initial_price=negotiation_result.get("last_user_price", base_price),
                user_factors_data=user_factors_dict,
                product_info={"requires_passport": True}
            )
            
            if merchant_result.get("status") == "agreed":
                negotiation_result = merchant_result
    
    # 8. 显示谈判结果
    print("=" * 80)
    print("📈 谈判结果")
    print("=" * 80)
    
    if negotiation_result.get("success") and negotiation_result.get("status") == "agreed":
        agreed_price = negotiation_result.get("agreed_price")
        rounds = negotiation_result.get("rounds", 0)
        
        print(f"✅ 谈判成功！")
        print(f"   达成价格: {agreed_price:.2f} 元")
        print(f"   谈判轮次: {rounds} 轮")
        print()
        
        # 9. 比较谈判价格和固定价格
        if user_willingness_no_negotiation >= merchant_acceptable_no_negotiation:
            fixed_price = (user_willingness_no_negotiation + merchant_acceptable_no_negotiation) / 2
            
            print("=" * 80)
            print("📊 谈判 vs 一口价 对比分析")
            print("=" * 80)
            
            user_comparison = user_agent.compare_with_fixed_price(
                fixed_price=fixed_price,
                negotiated_price=agreed_price
            )
            
            merchant_comparison = merchant_agent.compare_with_fixed_price(
                fixed_price=fixed_price,
                negotiated_price=agreed_price
            )
            
            print(f"一口价: {fixed_price:.2f} 元")
            print(f"谈判价: {agreed_price:.2f} 元")
            print()
            
            print(f"👤 用户视角:")
            print(f"   节省金额: {user_comparison['savings']:.2f} 元")
            print(f"   节省比例: {user_comparison['savings_percentage']:.2f}%")
            print(f"   更好的选择: {'谈判' if user_comparison['better_option'] == 'negotiation' else '一口价'}")
            print()
            
            print(f"🏪 商家视角:")
            print(f"   收入差异: {merchant_comparison['revenue_difference']:.2f} 元")
            print(f"   收入比例: {merchant_comparison['revenue_percentage']:.2f}%")
            print(f"   更好的选择: {'谈判' if merchant_comparison['better_option'] == 'negotiation' else '一口价'}")
            print()
            
            # 总体评估
            total_improvement = abs(user_comparison['savings_percentage']) + abs(merchant_comparison['revenue_percentage'])
            if total_improvement > 0:
                print(f"🎯 总体评估:")
                print(f"   谈判带来的总改善: {total_improvement:.2f}%")
                print(f"   ✅ 谈判博弈取得了比一口价更好的结果！")
    else:
        print(f"❌ 谈判未达成协议")
        print(f"   状态: {negotiation_result.get('status', 'unknown')}")
        print(f"   消息: {negotiation_result.get('message', '未知错误')}")
    
    print()
    print("=" * 80)


async def main():
    """主函数"""
    await example_airline_ticket_negotiation()


if __name__ == "__main__":
    asyncio.run(main())
