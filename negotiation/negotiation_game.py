#!/usr/bin/env python3
"""
动态谈判博弈算法模块
实现用户agent和商家agent之间的价格谈判，找到双方最优的均衡点
"""

import logging
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime
import numpy as np

logger = logging.getLogger("NegotiationGame")

class NegotiationStatus(Enum):
    """谈判状态"""
    INITIATED = "initiated"  # 已发起
    IN_PROGRESS = "in_progress"  # 进行中
    AGREED = "agreed"  # 已达成协议
    REJECTED = "rejected"  # 已拒绝
    TIMEOUT = "timeout"  # 超时
    CANCELLED = "cancelled"  # 已取消


@dataclass
class UserFactors:
    """用户购买意愿影响因素（92个因素）"""
    # A. 个人财务与支付能力
    user_cash_balance: float = 0.0
    investment_savings: float = 0.0
    total_available_assets: float = 0.0
    user_available_credit_limit: float = 0.0
    credit_limit: float = 0.0
    available_payment_methods: List[str] = field(default_factory=list)
    payment_subsidy_amount: float = 0.0
    credit_card_cashback: float = 0.0
    actual_payer: Optional[str] = None
    other_financial_info: Dict[str, Any] = field(default_factory=dict)
    
    # B. 时间可用性与紧迫感
    user_time_to_planned_trip_days: int = 0
    user_trip_urgency_level: float = 0.0  # 0-1, 1表示最紧急
    trip_postponable: bool = True
    trip_postponable_days: int = 0
    user_departure_time_flexibility_hours: float = 0.0
    booking_time_flexibility: float = 0.0  # 0-1
    order_confirmation_speed_requirement: float = 0.0  # 0-1
    user_personal_schedule_conflict_index: float = 0.0  # 0-1
    alternative_dates_schedule_conflict: float = 0.0  # 0-1
    departure_time_crowdedness: float = 0.0  # 0-1
    other_time_factors: Dict[str, Any] = field(default_factory=dict)
    
    # C. 购买意图与决策阶段
    user_current_purchase_intent_score: float = 0.0  # 0-1
    user_decision_stage: str = "browsing"  # browsing, comparing, deciding, purchasing
    decision_process: str = ""
    decision_preference_style: str = ""
    alternative_products: List[Dict[str, Any]] = field(default_factory=list)
    actual_payer_decision: Dict[str, Any] = field(default_factory=dict)
    companion_decision: Dict[str, Any] = field(default_factory=dict)
    influencer_decision: Dict[str, Any] = field(default_factory=dict)
    other_decision_factors: Dict[str, Any] = field(default_factory=dict)
    
    # D. 个人偏好与价值判断
    user_value_of_time_score: float = 0.0  # 0-1
    route_duration_preference: float = 0.0  # 0-1, 1表示偏好短途
    speed_efficiency_requirement: float = 0.0  # 0-1
    user_comfort_preference_score: float = 0.0  # 0-1
    user_risk_aversion_score: float = 0.0  # 0-1
    user_refund_flexibility_importance: float = 0.0  # 0-1
    travel_experience_preference: float = 0.0  # 0-1
    user_environmental_concern_level: float = 0.0  # 0-1
    user_spend_now_vs_save_tendency: float = 0.0  # 0-1, 1表示即时享乐
    refund_preference: float = 0.0  # 0-1
    service_quality_preference: float = 0.0  # 0-1
    user_promotion_response_speed: float = 0.0  # 0-1
    convenience_requirement: float = 0.0  # 0-1
    companion_preference: float = 0.0  # 0-1
    customer_service_preference: float = 0.0  # 0-1
    other_preferences: Dict[str, Any] = field(default_factory=dict)
    
    # E. 情绪、健康与认知状态
    user_current_mood_score: float = 0.5  # 0-1, 0.5表示中性
    user_current_fatigue_level: float = 0.0  # 0-1
    user_stress_level_today: float = 0.0  # 0-1
    user_current_health_status: str = "normal"
    user_attention_capacity_index: float = 1.0  # 0-1
    user_impulsivity_level: float = 0.0  # 0-1
    happiness_factors: List[str] = field(default_factory=list)
    unhappiness_factors: List[str] = field(default_factory=list)
    other_emotional_factors: Dict[str, Any] = field(default_factory=dict)
    
    # F. 个人身份与文件状态
    user_passport_on_person_flag: bool = False
    user_passport_validity_sufficient_flag: bool = False
    user_visa_ready_flag: bool = False
    user_travel_insurance_active_flag: bool = False
    user_id_card_available_flag: bool = False
    other_identity_factors: Dict[str, Any] = field(default_factory=dict)
    
    # G. 可得资源与替代安排
    user_private_vehicle_available_flag: bool = False
    user_flexible_work_arrangement_possible: bool = False
    user_backup_accommodation_booked_flag: bool = False
    itinerary_changeable: bool = False
    backup_itinerary: Dict[str, Any] = field(default_factory=dict)
    user_baggage_handling_capacity: float = 0.0
    user_other_ticket_refundability: float = 0.0  # 0-1
    user_leave_approval_probability: float = 0.0  # 0-1
    
    # H. 出行地点情况
    destination_preference: str = ""
    alternative_destinations: List[str] = field(default_factory=list)
    travel_distance_acceptance: float = 0.0  # 0-1
    local_consumption_level: float = 0.0
    local_economic_level: float = 0.0
    language_match: bool = False
    cultural_match: float = 0.0  # 0-1
    transportation_convenience: float = 0.0  # 0-1
    climate_match: float = 0.0  # 0-1
    safety_level: float = 0.0  # 0-1
    food_match: float = 0.0  # 0-1
    other_destination_factors: Dict[str, Any] = field(default_factory=dict)
    
    # I. 同行人情况
    companion_travel_willingness: float = 0.0  # 0-1
    companion_relationship: str = ""
    alternative_companions: List[str] = field(default_factory=list)
    companion_preferences: Dict[str, Any] = field(default_factory=dict)
    companion_cost_sharing: float = 0.0  # 0-1
    other_companion_factors: Dict[str, Any] = field(default_factory=dict)
    
    # J. 情境动机与偏好权重
    user_current_trip_purpose_score: float = 0.0  # 0-1
    user_cancel_tolerance_level: float = 0.0  # 0-1
    user_wait_for_deal_patience: float = 0.0  # 0-1
    user_privacy_importance_score: float = 0.0  # 0-1
    user_instant_gratification_tendency: float = 0.0  # 0-1
    user_confidence_in_future_travel_plans: float = 0.0  # 0-1


@dataclass
class MerchantFactors:
    """
    商家销售价格影响因素（面向“动态定价/动态开价”的全量特征集合）
    
    约定（建议，但不强制）：
    - *_rate / *_ratio / *_index / *_intensity / *_level / *_score 等字段尽量归一化到 0~1
    - *_change / *_change_rate 等字段尽量使用百分比变化（如 +0.05 表示 +5%）
    - 订单量、库存量等为非负数
    """
    # ------------------------------------------------------------------
    # 兼容旧字段（仍保留）
    # ------------------------------------------------------------------
    # 成本因素
    base_cost: float = 0.0  # 基础成本
    production_cost: float = 0.0  # 生产成本
    operational_cost: float = 0.0  # 运营成本
    inventory_cost: float = 0.0  # 库存成本
    marketing_cost: float = 0.0  # 营销成本
    logistics_cost: float = 0.0  # 物流成本
    service_cost: float = 0.0  # 服务成本
    fixed_cost: float = 0.0  # 固定成本
    variable_cost: float = 0.0  # 可变成本
    opportunity_cost: float = 0.0  # 机会成本
    
    # 生产计划因素
    production_capacity: int = 0  # 生产能力/座位容量
    current_inventory: int = 0  # 当前库存（旧字段；新字段用 current_remaining_inventory）
    production_schedule: Dict[str, Any] = field(default_factory=dict)  # 生产计划
    inventory_turnover_rate: float = 0.0  # 库存周转率
    seasonal_demand: float = 0.0  # 季节性需求 0-1
    demand_forecast: float = 0.0  # 需求预测
    supply_chain_status: str = "normal"  # 供应链状态
    
    # 盈利目标因素
    target_profit_margin: float = 0.0  # 目标利润率 0-1
    minimum_profit_margin: float = 0.0  # 最低利润率 0-1
    revenue_target: float = 0.0  # 收入目标
    market_share_target: float = 0.0  # 市场份额目标
    competitive_pricing: float = 0.0  # 竞争价格（旧字段；更细粒度见 competitor_current_lowest_price）
    price_elasticity: float = 0.0  # 价格弹性
    
    # 市场因素
    market_demand: float = 0.0  # 市场需求 0-1
    competitor_prices: List[float] = field(default_factory=list)  # 竞争对手价格（列表）
    market_position: str = "medium"  # 市场定位: low, medium, high
    brand_value: float = 0.0  # 品牌价值 0-1
    
    # ------------------------------------------------------------------
    # 新增：你补充的 1~90 动态因素（按类别）
    # ------------------------------------------------------------------
    # 一、订单情况（1~17）
    orders_last_1h: float = 0.0
    orders_last_1d: float = 0.0
    orders_last_1w: float = 0.0
    orders_last_1m: float = 0.0
    orders_yoy_change_rate: float = 0.0
    orders_mom_change_rate: float = 0.0
    real_time_demand_volatility: float = 0.0
    avg_order_value: float = 0.0
    real_time_price_comparison_intensity: float = 0.0
    search_keyword_popularity: float = 0.0
    queue_waiting_count: float = 0.0
    queue_waiting_time: float = 0.0
    flash_sale_heat: float = 0.0
    real_time_abandonment_rate: float = 0.0
    order_speed: float = 0.0
    repurchase_rate: float = 0.0
    recommendation_probability: float = 0.0
    recommendation_to_order_conversion: float = 0.0
    order_time_distribution: Dict[str, Any] = field(default_factory=dict)
    order_frequency_distribution: Dict[str, Any] = field(default_factory=dict)
    order_active_cancel_rate: float = 0.0
    order_active_change_rate: float = 0.0
    
    # 二、库存、供给与运力状态（18~33）
    current_remaining_inventory: int = 0
    remaining_inventory_ratio: float = 0.0
    avg_cost_per_unit_inventory: float = 0.0
    real_time_load_factor: float = 0.0
    inventory_depletion_acceleration: float = 0.0
    temporary_capacity_adjustment: float = 0.0
    order_fulfillment_rate: float = 0.0
    real_time_flight_cancellation_rate: float = 0.0
    real_time_flight_delay_rate: float = 0.0
    codeshare_capacity_change: float = 0.0
    daily_flight_density: float = 0.0
    extra_flight_activation: float = 0.0
    released_inventory_from_cancellations: float = 0.0
    inventory_returned_from_changes: float = 0.0
    historical_overbooking_unfulfilled: float = 0.0
    overbooking_risk_level: float = 0.0
    
    # 三、时间临近性与出行窗口（34~39）
    time_to_departure: float = 0.0  # 建议用“小时”
    near_departure_price_volatility: float = 0.0
    near_departure_price_sensitivity: float = 0.0
    sales_time_distribution: Dict[str, Any] = field(default_factory=dict)
    last_minute_demand_spike: float = 0.0
    real_time_price_update_frequency: float = 0.0
    
    # 四、竞争对手实时行为（40~53）
    competitor_current_lowest_price: float = 0.0
    competitor_price_change_rate: float = 0.0
    competitor_promotion_flag: bool = False
    route_price_spread: float = 0.0
    real_time_price_rank: float = 0.0
    competitor_inventory_tightness: float = 0.0
    competing_flights_same_time: float = 0.0
    competitor_seat_release: float = 0.0
    competitor_price_response_speed: float = 0.0
    market_lowest_price_index: float = 0.0
    real_time_market_average_price: float = 0.0
    price_dispersion_index: float = 0.0
    real_time_price_war_intensity: float = 0.0
    substitute_transport_price: float = 0.0
    
    # 五、环境、事件与运行状态（54~67）
    real_time_weather_impact_index: float = 0.0
    severe_weather_alert_flag: bool = False
    temporary_airspace_restriction: bool = False
    airport_congestion_index: float = 0.0
    security_queue_time: float = 0.0
    flight_operation_stability_index: float = 1.0
    cascade_cancellation_risk: float = 0.0
    unexpected_public_event_flag: bool = False
    labor_disruption_flag: bool = False
    real_time_fuel_price_change: float = 0.0
    real_time_exchange_rate_change: float = 0.0
    same_day_policy_announcement: bool = False
    route_security_level_change: float = 0.0
    real_time_carbon_price_change: float = 0.0
    
    # 六、渠道、用户与定价系统行为（68~78）
    real_time_channel_traffic_distribution: Dict[str, Any] = field(default_factory=dict)
    channel_orders_and_conversion: Dict[str, Any] = field(default_factory=dict)
    marketing_channel_traffic_distribution: Dict[str, Any] = field(default_factory=dict)
    marketing_channel_orders_and_conversion: Dict[str, Any] = field(default_factory=dict)
    channel_avg_acquisition_cost: Dict[str, float] = field(default_factory=dict)
    marketing_channel_avg_acquisition_cost: Dict[str, float] = field(default_factory=dict)
    user_acquisition_channel: Optional[str] = None
    user_acquisition_cost: float = 0.0
    new_orders_per_order: float = 0.0
    new_orders_per_customer: float = 0.0
    channel_rating_score: float = 0.0
    rating_delta_to_order_lift: float = 0.0
    
    # 七、商家经营情况（79~90）
    sales_target_day: float = 0.0
    sales_target_week: float = 0.0
    sales_target_month: float = 0.0
    sales_target_completion_ratio: float = 0.0
    profit_target_day: float = 0.0
    profit_target_week: float = 0.0
    profit_target_month: float = 0.0
    profit_target_completion_ratio: float = 0.0
    gross_margin: float = 0.0
    spend_target_day: float = 0.0
    spend_target_week: float = 0.0
    spend_target_month: float = 0.0
    spend_target_completion_ratio: float = 0.0
    inventory_target_day: float = 0.0
    inventory_target_week: float = 0.0
    inventory_target_month: float = 0.0
    inventory_target_completion_ratio: float = 0.0
    cashflow_target_day: float = 0.0
    cashflow_target_week: float = 0.0
    cashflow_target_month: float = 0.0
    cashflow_target_completion_ratio: float = 0.0
    
    # 其他因素（兜底扩展）
    other_factors: Dict[str, Any] = field(default_factory=dict)


@dataclass
class NegotiationConditions:
    """谈判条件（成交确定性类）"""
    # 1. 是否立即购买
    commit_immediate_purchase: bool = False
    
    # 2. 是否立即付款
    pay_immediately_flag: bool = False
    
    # 3. 支付到账速度（小时，0表示立即到账）
    payment_settlement_speed: float = 24.0  # 默认24小时内
    
    # 4. 是否使用现金支付
    use_cash_payment: bool = False
    
    # 5. 是否接受退改无退款（停止比价）
    stop_price_comparison_flag: bool = False
    
    # 6. 是否需要他人同意（无需第三方决策）
    no_third_party_decision_flag: bool = False
    
    # 7. 是否无需试用
    no_trial_required_flag: bool = False
    
    # 8. 是否接受期货（接受现货）
    accept_in_stock_item_flag: bool = True  # 默认接受现货
    
    # 9. 是否可等待及可等待的时长（小时，0表示不可等待）
    can_wait: bool = False
    wait_duration_hours: float = 0.0
    
    # 10. 是否可支付订金及订金数额（0表示不支付订金）
    can_pay_deposit: bool = False
    deposit_amount: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NegotiationConditions":
        """从字典创建对象"""
        return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})
    
    def calculate_price_adjustment(self, base_price: float) -> float:
        """
        根据条件计算价格调整系数
        
        Args:
            base_price: 基础价格
            
        Returns:
            价格调整系数（>1表示涨价，<1表示降价）
        """
        adjustment = 1.0
        
        # 1. 立即购买 → 降价5%（确定性高）
        if self.commit_immediate_purchase:
            adjustment *= 0.95
        
        # 2. 立即付款 → 降价3%（资金快速到账）
        if self.pay_immediately_flag:
            adjustment *= 0.97
        
        # 3. 支付到账速度越快 → 降价越多（最多5%）
        if self.payment_settlement_speed <= 1.0:  # 1小时内
            adjustment *= 0.95
        elif self.payment_settlement_speed <= 6.0:  # 6小时内
            adjustment *= 0.97
        elif self.payment_settlement_speed <= 24.0:  # 24小时内
            adjustment *= 0.99
        
        # 4. 现金支付 → 降价2%（无手续费）
        if self.use_cash_payment:
            adjustment *= 0.98
        
        # 5. 接受退改无退款 → 降价8%（确定性高，商家风险低）
        if self.stop_price_comparison_flag:
            adjustment *= 0.92
        
        # 6. 无需第三方决策 → 降价3%（决策快）
        if self.no_third_party_decision_flag:
            adjustment *= 0.97
        
        # 7. 无需试用 → 降价2%（直接购买）
        if self.no_trial_required_flag:
            adjustment *= 0.98
        
        # 8. 接受期货（不接受现货） → 降价5%（商家库存压力小）
        if not self.accept_in_stock_item_flag:
            adjustment *= 0.95
        
        # 9. 可等待 → 根据等待时长降价（最多10%）
        if self.can_wait:
            if self.wait_duration_hours >= 168:  # 一周以上
                adjustment *= 0.90
            elif self.wait_duration_hours >= 72:  # 3天以上
                adjustment *= 0.93
            elif self.wait_duration_hours >= 24:  # 1天以上
                adjustment *= 0.96
        
        # 10. 支付订金 → 根据订金比例降价（最多8%）
        if self.can_pay_deposit and self.deposit_amount > 0:
            deposit_ratio = min(self.deposit_amount / base_price, 0.5)  # 最多50%订金
            adjustment *= (1.0 - deposit_ratio * 0.16)  # 最多降价8%
        
        return adjustment


@dataclass
class NegotiationOffer:
    """谈判报价（包含价格和条件）"""
    offer_id: str
    party: str  # "user" or "merchant"
    price: float
    currency: str = "USD"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    reasoning: str = ""
    factors_considered: Dict[str, Any] = field(default_factory=dict)
    is_final: bool = False  # 是否为最终报价
    
    # 新增：谈判条件
    conditions: Optional[NegotiationConditions] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = asdict(self)
        if self.conditions:
            result["conditions"] = self.conditions.to_dict()
        return result


@dataclass
class NegotiationSession:
    """谈判会话"""
    session_id: str
    product_id: str
    product_name: str
    user_factors: UserFactors
    merchant_factors: MerchantFactors
    initial_user_price: float
    initial_merchant_price: float
    status: NegotiationStatus = NegotiationStatus.INITIATED
    offers: List[NegotiationOffer] = field(default_factory=list)
    agreed_price: Optional[float] = None
    agreed_conditions: Optional[NegotiationConditions] = None  # 新增：达成的条件
    max_rounds: int = 10
    current_round: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = asdict(self)
        result["status"] = self.status.value
        if self.agreed_conditions:
            result["agreed_conditions"] = self.agreed_conditions.to_dict()
        return result


class NegotiationGame:
    """动态谈判博弈算法"""
    
    def __init__(self):
        """初始化博弈算法"""
        self.sessions: Dict[str, NegotiationSession] = {}
        logger.info("✅ NegotiationGame initialized")
    
    def calculate_user_willingness_price(
        self,
        base_price: float,
        user_factors: UserFactors,
        product_info: Dict[str, Any]
    ) -> float:
        """
        根据用户因素计算用户愿意支付的价格
        
        Args:
            base_price: 基础价格
            user_factors: 用户因素
            product_info: 商品信息
            
        Returns:
            用户愿意支付的价格
        """
        # 基础价格调整系数
        adjustment_factor = 1.0
        
        # A. 个人财务与支付能力影响
        financial_factor = self._calculate_financial_factor(user_factors, base_price)
        adjustment_factor *= financial_factor
        
        # B. 时间紧迫感影响（越紧急，愿意支付更多）
        urgency_factor = 1.0 + user_factors.user_trip_urgency_level * 0.2
        adjustment_factor *= urgency_factor
        
        # C. 购买意图影响
        intent_factor = 0.7 + user_factors.user_current_purchase_intent_score * 0.3
        adjustment_factor *= intent_factor
        
        # D. 个人偏好影响
        preference_factor = self._calculate_preference_factor(user_factors)
        adjustment_factor *= preference_factor
        
        # E. 情绪状态影响
        mood_factor = 0.9 + (user_factors.user_current_mood_score - 0.5) * 0.2
        adjustment_factor *= mood_factor
        
        # F. 文件准备状态影响
        if not user_factors.user_passport_validity_sufficient_flag and product_info.get("requires_passport", False):
            adjustment_factor *= 0.8  # 文件未准备好，降低支付意愿
        
        # G. 替代方案影响
        alternative_factor = self._calculate_alternative_factor(user_factors)
        adjustment_factor *= alternative_factor
        
        # H. 目的地影响
        destination_factor = self._calculate_destination_factor(user_factors)
        adjustment_factor *= destination_factor
        
        # I. 同行人影响
        companion_factor = 1.0 + user_factors.companion_travel_willingness * 0.1
        adjustment_factor *= companion_factor
        
        # J. 情境动机影响
        purpose_factor = 0.8 + user_factors.user_current_trip_purpose_score * 0.2
        adjustment_factor *= purpose_factor
        
        # 计算最终价格（确保在合理范围内）
        final_price = base_price * adjustment_factor
        
        # 根据支付能力限制价格上限
        max_affordable = (
            user_factors.user_cash_balance +
            user_factors.user_available_credit_limit * 0.3  # 只使用30%的信用额度
        )
        final_price = min(final_price, max_affordable)
        
        # 确保价格不低于基础价格的50%
        final_price = max(final_price, base_price * 0.5)
        
        logger.debug(f"用户价格计算: 基础价格={base_price:.2f}, 调整系数={adjustment_factor:.3f}, 最终价格={final_price:.2f}")
        
        return final_price
    
    def calculate_merchant_acceptable_price(
        self,
        base_price: float,
        merchant_factors: MerchantFactors,
        product_info: Dict[str, Any]
    ) -> float:
        """
        根据商家因素计算商家可接受的最低价格
        
        基于以下6个核心因素：
        1. 总成本：基础成本 + 生产成本 + 运营成本等
        2. 最低利润：确保至少达到最低利润率
        3. 市场需求：需求高时可以维持较高价格
        4. 库存压力：库存越多，越愿意降价（最多-15%）
        5. 竞争价格：考虑竞争对手价格
        6. 季节性需求：季节性因素影响价格
        
        Args:
            base_price: 基础价格
            merchant_factors: 商家因素
            product_info: 商品信息
            
        Returns:
            商家可接受的最低价格
        """
        def _clamp01(x: Any) -> float:
            try:
                return max(0.0, min(1.0, float(x)))
            except Exception:
                return 0.0
        
        def _safe_float(x: Any, default: float = 0.0) -> float:
            try:
                return float(x)
            except Exception:
                return default
        
        # ============================================================================
        # 因素1: 总成本 - 基础成本 + 生产成本 + 运营成本等
        # ============================================================================
        total_cost = (
            merchant_factors.base_cost +
            merchant_factors.production_cost +
            merchant_factors.operational_cost +
            merchant_factors.inventory_cost +
            merchant_factors.logistics_cost +
            merchant_factors.service_cost
        )
        
        # 实时成本冲击（燃油/汇率/碳价等），按“百分比变化”注入
        fuel_change = _safe_float(getattr(merchant_factors, "real_time_fuel_price_change", 0.0), 0.0)
        fx_change = _safe_float(getattr(merchant_factors, "real_time_exchange_rate_change", 0.0), 0.0)
        carbon_change = _safe_float(getattr(merchant_factors, "real_time_carbon_price_change", 0.0), 0.0)
        cost_shock_multiplier = 1.0 + 0.30 * fuel_change + 0.10 * fx_change + 0.05 * carbon_change
        # 保护：避免异常数据把成本变成负数
        cost_shock_multiplier = max(0.7, min(1.8, cost_shock_multiplier))
        total_cost *= cost_shock_multiplier
        
        # 运行/履约风险（取消/延误/天气/拥堵/连锁风险/超售风险）→ 期望成本上浮
        cancel_rate = _clamp01(getattr(merchant_factors, "real_time_flight_cancellation_rate", 0.0))
        delay_rate = _clamp01(getattr(merchant_factors, "real_time_flight_delay_rate", 0.0))
        weather_impact = _clamp01(getattr(merchant_factors, "real_time_weather_impact_index", 0.0))
        airport_congestion = _clamp01(getattr(merchant_factors, "airport_congestion_index", 0.0))
        cascade_risk = _clamp01(getattr(merchant_factors, "cascade_cancellation_risk", 0.0))
        overbooking_risk = _clamp01(getattr(merchant_factors, "overbooking_risk_level", 0.0))
        stability = _clamp01(getattr(merchant_factors, "flight_operation_stability_index", 1.0))
        fulfillment_rate = _clamp01(getattr(merchant_factors, "order_fulfillment_rate", 1.0))
        
        binary_risk = 0.0
        binary_risk += 0.08 if getattr(merchant_factors, "severe_weather_alert_flag", False) else 0.0
        binary_risk += 0.05 if getattr(merchant_factors, "temporary_airspace_restriction", False) else 0.0
        binary_risk += 0.06 if getattr(merchant_factors, "unexpected_public_event_flag", False) else 0.0
        binary_risk += 0.05 if getattr(merchant_factors, "labor_disruption_flag", False) else 0.0
        binary_risk += 0.04 if getattr(merchant_factors, "same_day_policy_announcement", False) else 0.0
        
        risk_premium = (
            0.35 * cancel_rate +
            0.15 * delay_rate +
            0.10 * weather_impact +
            0.08 * airport_congestion +
            0.12 * cascade_risk +
            0.10 * overbooking_risk +
            0.10 * (1.0 - fulfillment_rate) +
            binary_risk
        )
        # 稳定性高 → 抵消部分风险溢价
        risk_premium *= (1.2 - 0.6 * stability)
        risk_premium = max(0.0, min(0.6, risk_premium))
        total_cost *= (1.0 + risk_premium)
        
        # 渠道获客成本（若有）作为“准可变成本”计入
        total_cost += _safe_float(getattr(merchant_factors, "user_acquisition_cost", 0.0), 0.0)
        
        # ------------- 2) 库存与供给视角：算出有效库存 -------------
        remaining_inventory = int(getattr(merchant_factors, "current_remaining_inventory", 0) or 0)
        if remaining_inventory <= 0:
            # 兼容旧字段
            remaining_inventory = int(getattr(merchant_factors, "current_inventory", 0) or 0)
        
        remaining_ratio = _safe_float(getattr(merchant_factors, "remaining_inventory_ratio", 0.0), 0.0)
        if remaining_ratio <= 0 and merchant_factors.production_capacity > 0 and remaining_inventory >= 0:
            remaining_ratio = remaining_inventory / max(merchant_factors.production_capacity, 1)
        # 若提供了实时座率，可用于推断剩余比例（对机票/运力尤其有效）
        if remaining_ratio <= 0:
            load_factor = _clamp01(getattr(merchant_factors, "real_time_load_factor", 0.0))
            if load_factor > 0:
                remaining_ratio = max(0.0, 1.0 - load_factor)
        remaining_ratio = max(0.0, min(1.0, remaining_ratio))
        
        # 考虑固定成本和可变成本
        # 说明：production_cost 已在 total_cost 中包含；这里避免重复叠加。
        cost_per_unit = total_cost + merchant_factors.variable_cost + merchant_factors.opportunity_cost
        if remaining_inventory <= 0:
            # 无库存时，通常履约/调度的机会成本更敏感（轻微上浮）
            cost_per_unit *= 1.03
        
        # 如果提供了“每单位库存平均成本”，用于强化成本下界（尤其对机票座位这类库存）
        avg_inv_cost = _safe_float(getattr(merchant_factors, "avg_cost_per_unit_inventory", 0.0), 0.0)
        if avg_inv_cost > 0:
            cost_per_unit = max(cost_per_unit, avg_inv_cost)
        
        # 成本兜底：如果成本数据缺失（接近0），用 base_price 推断一个保守成本下界
        if cost_per_unit <= 0 and base_price > 0:
            cost_per_unit = base_price * 0.6
        
        # ============================================================================
        # 因素2: 最低利润 - 确保至少达到最低利润率
        # ============================================================================
        min_margin = max(0.0, _safe_float(merchant_factors.minimum_profit_margin, 0.0))
        min_profit = cost_per_unit * min_margin
        min_acceptable_price = cost_per_unit + min_profit
        
        # ------------- 4) 需求强弱（订单/搜索/转化/波动）→ 影响“最低可接受价”的弹性 -------------
        market_demand = _clamp01(getattr(merchant_factors, "market_demand", 0.0))
        search_pop = _clamp01(getattr(merchant_factors, "search_keyword_popularity", 0.0))
        abandon = _clamp01(getattr(merchant_factors, "real_time_abandonment_rate", 0.0))
        price_compare = _clamp01(getattr(merchant_factors, "real_time_price_comparison_intensity", 0.0))
        demand_vol = _clamp01(getattr(merchant_factors, "real_time_demand_volatility", 0.0))
        last_minute_spike = _clamp01(getattr(merchant_factors, "last_minute_demand_spike", 0.0))
        flash_heat = _clamp01(getattr(merchant_factors, "flash_sale_heat", 0.0))
        repurchase = _clamp01(getattr(merchant_factors, "repurchase_rate", 0.0))
        reco_prob = _clamp01(getattr(merchant_factors, "recommendation_probability", 0.0))
        queue_count = _safe_float(getattr(merchant_factors, "queue_waiting_count", 0.0), 0.0)
        queue_time = _safe_float(getattr(merchant_factors, "queue_waiting_time", 0.0), 0.0)
        # 简单归一化：排队人数/时长越大 → 需求更强
        queue_signal = max(0.0, min(1.0, 0.02 * queue_count + 0.01 * queue_time))
        
        # 需求指数（0~1）：越高表示越“卖方市场”
        demand_index = (
            0.45 * market_demand +
            0.20 * search_pop +
            0.20 * (1.0 - abandon) +
            0.10 * last_minute_spike +
            0.10 * flash_heat +
            0.08 * repurchase +
            0.07 * reco_prob +
            0.10 * queue_signal
        )
        demand_index = max(0.0, min(1.0, demand_index))
        
        # 需求波动越大/比价越强 → 更“买方市场”，最低价更需要贴近市场（让利换确定性）
        demand_softening = 0.20 * price_compare + 0.15 * demand_vol
        demand_softening = max(0.0, min(0.35, demand_softening))
        
        # ============================================================================
        # 因素3: 市场需求 - 需求高时可以维持较高价格
        # ============================================================================
        # demand_factor：需求越强 → 最低可接受价可略抬；需求越弱/比价越强 → 略降
        demand_factor = 0.92 + 0.12 * demand_index - demand_softening
        demand_factor = max(0.75, min(1.10, demand_factor))
        min_acceptable_price *= demand_factor
        
        # ============================================================================
        # 因素4: 库存压力 - 库存越多，越愿意降价（最多-15%）
        # ============================================================================
        # 库存压力（剩余越多 → 越愿意降价；剩余越少 → 更不愿让利）
        inventory_discount = 1.0 - remaining_ratio * 0.15  # 最多 -15%
        inventory_discount = max(0.85, min(1.0, inventory_discount))
        min_acceptable_price *= inventory_discount
        
        # 库存消耗加速（卖得快）→ 最低价可以更硬；反之更软
        depletion_acc = _clamp01(getattr(merchant_factors, "inventory_depletion_acceleration", 0.0))
        min_acceptable_price *= (0.98 + 0.06 * depletion_acc)  # 约 -2% ~ +4%
        
        # 临期（time_to_departure 越小影响越大）
        ttd_hours = _safe_float(getattr(merchant_factors, "time_to_departure", 0.0), 0.0)
        near_sens = _clamp01(getattr(merchant_factors, "near_departure_price_sensitivity", 0.0))
        if ttd_hours > 0:
            near_factor_strength = near_sens * max(0.0, min(1.0, (48.0 - ttd_hours) / 48.0))  # 48h 内线性增强
            # 剩余少（<20%）→ 溢价；剩余多（>60%）→ 让利
            if remaining_ratio < 0.2:
                min_acceptable_price *= (1.0 + 0.18 * near_factor_strength)
            elif remaining_ratio > 0.6:
                min_acceptable_price *= (1.0 - 0.14 * near_factor_strength)
        
        # ============================================================================
        # 因素5: 竞争价格 - 考虑竞争对手价格
        # ============================================================================
        competitor_low = _safe_float(getattr(merchant_factors, "competitor_current_lowest_price", 0.0), 0.0)
        market_avg = _safe_float(getattr(merchant_factors, "real_time_market_average_price", 0.0), 0.0)
        price_war = _clamp01(getattr(merchant_factors, "real_time_price_war_intensity", 0.0))
        competitor_tight = _clamp01(getattr(merchant_factors, "competitor_inventory_tightness", 0.0))
        competitor_promo = 1.0 if getattr(merchant_factors, "competitor_promotion_flag", False) else 0.0
        substitute_price = _safe_float(getattr(merchant_factors, "substitute_transport_price", 0.0), 0.0)
        
        # 若没有 competitor_current_lowest_price，用 competitor_prices 的最小值兜底
        if competitor_low <= 0 and merchant_factors.competitor_prices:
            try:
                competitor_low = float(np.min(merchant_factors.competitor_prices))
            except Exception:
                competitor_low = 0.0
        
        # 竞争“降价压力”：价格战强 + 比价强 → 让利换成交概率
        # 替代交通更便宜/对手在促销 → 竞争压力更大
        substitute_pressure = 0.0
        if substitute_price > 0 and base_price > 0:
            substitute_pressure = max(0.0, min(0.12, (base_price - substitute_price) / base_price * 0.12))
        
        competition_pressure = max(
            0.0,
            min(
                0.55,
                0.30 * price_war +
                0.20 * price_compare +
                0.08 * competitor_promo +
                substitute_pressure
            ),
        )
        
        # 竞争“提价空间”：对手库存紧 + 自身库存紧（remaining_ratio低）→ 更硬
        tightness_boost = max(0.0, min(0.25, 0.18 * competitor_tight + 0.12 * (1.0 - remaining_ratio)))
        
        min_acceptable_price *= (1.0 - competition_pressure + tightness_boost)
        
        # 市场锚：若我们最低价明显高于市场锚，且竞争压力很大，则向下修正（但不破成本底线）
        if market_avg > 0 and min_acceptable_price > market_avg * 1.25 and price_war > 0.3:
            min_acceptable_price = max(min_acceptable_price * 0.95, cost_per_unit * (1.0 + min_margin))
        if competitor_low > 0 and min_acceptable_price > competitor_low * 1.35 and price_war > 0.4:
            min_acceptable_price = max(min_acceptable_price * 0.96, cost_per_unit * (1.0 + min_margin))
        
        # ============================================================================
        # 因素6: 季节性需求 - 季节性因素影响价格
        # ============================================================================
        seasonal_factor = 0.9 + _clamp01(getattr(merchant_factors, "seasonal_demand", 0.0)) * 0.1
        min_acceptable_price *= seasonal_factor
        
        # 经营目标压力：销量未达标→更愿意让利；利润未达标→更不愿让利
        sales_completion = _clamp01(getattr(merchant_factors, "sales_target_completion_ratio", 0.0))
        profit_completion = _clamp01(getattr(merchant_factors, "profit_target_completion_ratio", 0.0))
        # 销量差距：最多 -6%；利润差距：最多 +6%
        sales_pressure_discount = (1.0 - sales_completion) * 0.06
        profit_pressure_premium = (1.0 - profit_completion) * 0.06
        min_acceptable_price *= (1.0 - sales_pressure_discount + profit_pressure_premium)
        
        # ------------- 8) 最终保护：不低于成本底线 -------------
        # 至少 1% 利润，且不低于“最低利润率”约束
        floor_multiplier = max(1.01, 1.0 + min_margin)
        min_acceptable_price = max(min_acceptable_price, cost_per_unit * floor_multiplier)
        
        logger.debug(
            "商家价格计算: 基础价格=%.2f, 总成本(含冲击/风险)=%.2f, 库存剩余=%s, 剩余比=%.3f, 最低可接受价格=%.2f",
            base_price,
            total_cost,
            remaining_inventory,
            remaining_ratio,
            min_acceptable_price,
        )
        
        return min_acceptable_price
    
    def _calculate_financial_factor(self, user_factors: UserFactors, base_price: float) -> float:
        """计算财务因素影响"""
        # 计算可用资金比例
        total_available = (
            user_factors.user_cash_balance +
            user_factors.user_available_credit_limit * 0.3
        )
        
        if total_available == 0:
            return 0.5  # 无资金，大幅降低支付意愿
        
        affordability_ratio = total_available / base_price
        
        if affordability_ratio >= 3.0:
            return 1.2  # 资金充足，可以支付更高价格
        elif affordability_ratio >= 2.0:
            return 1.1
        elif affordability_ratio >= 1.5:
            return 1.0
        elif affordability_ratio >= 1.0:
            return 0.9
        else:
            return 0.7  # 资金紧张，降低支付意愿
    
    def _calculate_preference_factor(self, user_factors: UserFactors) -> float:
        """计算偏好因素影响"""
        factor = 1.0
        
        # 舒适度偏好
        factor += user_factors.user_comfort_preference_score * 0.1
        
        # 服务质量偏好
        factor += user_factors.service_quality_preference * 0.1
        
        # 促销响应
        factor += user_factors.user_promotion_response_speed * 0.05
        
        # 风险规避（风险规避高，愿意支付更多以获得保障）
        factor += user_factors.user_risk_aversion_score * 0.1
        
        return factor
    
    def _calculate_alternative_factor(self, user_factors: UserFactors) -> float:
        """计算替代方案影响"""
        if user_factors.user_private_vehicle_available_flag:
            return 0.9  # 有替代交通工具，降低支付意愿
        
        if user_factors.user_flexible_work_arrangement_possible:
            return 0.95  # 工作安排灵活，可以等待更好的价格
        
        return 1.0
    
    def _calculate_destination_factor(self, user_factors: UserFactors) -> float:
        """计算目的地因素影响"""
        factor = 1.0
        
        # 目的地偏好
        if user_factors.destination_preference:
            factor += 0.1
        
        # 安全程度
        factor += user_factors.safety_level * 0.1
        
        # 文化匹配
        factor += user_factors.cultural_match * 0.05
        
        return factor
    
    def initiate_negotiation(
        self,
        session_id: str,
        product_id: str,
        product_name: str,
        base_price: float,
        user_factors: UserFactors,
        merchant_factors: MerchantFactors,
        product_info: Optional[Dict[str, Any]] = None
    ) -> NegotiationSession:
        """
        发起谈判
        
        步骤1: 初始报价 - 双方根据各自因素计算初始价格
        
        Args:
            session_id: 会话ID
            product_id: 商品ID
            product_name: 商品名称
            base_price: 基础价格
            user_factors: 用户因素
            merchant_factors: 商家因素
            product_info: 商品信息
            
        Returns:
            谈判会话对象
        """
        if product_info is None:
            product_info = {}
        
        # 计算初始价格
        user_willingness_price = self.calculate_user_willingness_price(
            base_price, user_factors, product_info
        )
        
        merchant_acceptable_price = self.calculate_merchant_acceptable_price(
            base_price, merchant_factors, product_info
        )
        
        # 创建谈判会话
        session = NegotiationSession(
            session_id=session_id,
            product_id=product_id,
            product_name=product_name,
            user_factors=user_factors,
            merchant_factors=merchant_factors,
            initial_user_price=user_willingness_price,
            initial_merchant_price=merchant_acceptable_price,
            status=NegotiationStatus.INITIATED
        )
        
        # 添加初始报价
        user_offer = NegotiationOffer(
            offer_id=f"{session_id}_user_0",
            party="user",
            price=user_willingness_price,
            reasoning="基于用户财务状况、时间紧迫性和购买意愿计算的初始报价"
        )
        session.offers.append(user_offer)
        
        merchant_offer = NegotiationOffer(
            offer_id=f"{session_id}_merchant_0",
            party="merchant",
            price=merchant_acceptable_price,
            reasoning="基于成本、库存和盈利目标计算的最低可接受价格"
        )
        session.offers.append(merchant_offer)
        
        self.sessions[session_id] = session
        session.status = NegotiationStatus.IN_PROGRESS
        
        logger.info(f"✅ 谈判会话已发起: {session_id}, 用户报价={user_willingness_price:.2f}, 商家报价={merchant_acceptable_price:.2f}")
        
        return session
    
    def make_offer(
        self,
        session_id: str,
        party: str,
        price: float,
        reasoning: str = "",
        is_final: bool = False,
        conditions: Optional[NegotiationConditions] = None
    ) -> Tuple[bool, Optional[NegotiationOffer], str]:
        """
        提出报价（包含价格和条件）
        
        Args:
            session_id: 会话ID
            party: 报价方 ("user" or "merchant")
            price: 报价
            reasoning: 报价理由
            is_final: 是否为最终报价
            conditions: 谈判条件（可选）
            
        Returns:
            (是否成功, 报价对象, 消息)
        """
        if session_id not in self.sessions:
            return False, None, f"谈判会话不存在: {session_id}"
        
        session = self.sessions[session_id]
        
        if session.status != NegotiationStatus.IN_PROGRESS:
            return False, None, f"谈判会话状态不允许报价: {session.status.value}"
        
        # 检查轮次限制
        if session.current_round >= session.max_rounds:
            session.status = NegotiationStatus.TIMEOUT
            return False, None, "已达到最大谈判轮次"
        
        # 如果有条件，根据条件调整价格
        adjusted_price = price
        if conditions:
            adjustment = conditions.calculate_price_adjustment(price)
            adjusted_price = price * adjustment
            if reasoning:
                reasoning += f"（条件调整后价格: {adjusted_price:.2f}）"
        
        # 创建报价
        offer = NegotiationOffer(
            offer_id=f"{session_id}_{party}_{session.current_round + 1}",
            party=party,
            price=adjusted_price,
            reasoning=reasoning,
            is_final=is_final,
            conditions=conditions
        )
        
        session.offers.append(offer)
        session.current_round += 1
        session.updated_at = datetime.now().isoformat()
        
        condition_info = ""
        if conditions:
            condition_info = f", 条件: {len([k for k, v in conditions.to_dict().items() if v])}项"
        
        logger.info(f"📝 {party} 提出报价: {adjusted_price:.2f}{condition_info}, 轮次: {session.current_round}")
        
        return True, offer, "报价已提交"
    
    def evaluate_offer(
        self,
        session_id: str,
        offer: NegotiationOffer
    ) -> Tuple[bool, str, Optional[float], Optional[NegotiationConditions]]:
        """
        评估报价，判断是否接受（考虑价格和条件）
        
        Args:
            session_id: 会话ID
            offer: 报价对象
            
        Returns:
            (是否接受, 消息, 建议价格, 建议条件)
        """
        if session_id not in self.sessions:
            return False, "谈判会话不存在", None, None
        
        session = self.sessions[session_id]
        
        if offer.party == "user":
            # 商家评估用户报价
            merchant_min_price = session.initial_merchant_price
            
            # 考虑谈判过程中的让步
            concession_factor = 1.0 - (session.current_round * 0.02)  # 每轮让步2%
            merchant_min_price *= concession_factor
            
            # 如果报价包含条件，根据条件进一步调整可接受价格
            # 用户提出的条件对商家有利（如立即购买、立即付款），商家可以接受更低的价格
            if offer.conditions:
                condition_adjustment = offer.conditions.calculate_price_adjustment(merchant_min_price)
                # 条件调整系数 < 1.0 表示可以降价，所以降低商家最低可接受价格
                merchant_min_price *= condition_adjustment
            
            if offer.price >= merchant_min_price:
                # 接受报价
                session.status = NegotiationStatus.AGREED
                session.agreed_price = offer.price
                session.agreed_conditions = offer.conditions
                condition_msg = f"，条件: {offer.conditions.to_dict()}" if offer.conditions else ""
                return True, f"商家接受用户报价: {offer.price:.2f}{condition_msg}", offer.price, offer.conditions
            else:
                # 拒绝，建议新价格和条件
                suggested_price = (merchant_min_price + offer.price) / 2
                # 如果用户提出了条件，商家可以提出反条件
                suggested_conditions = None
                if offer.conditions:
                    # 商家可以提出更有利于自己的条件组合
                    suggested_conditions = NegotiationConditions(
                        commit_immediate_purchase=True,  # 商家希望立即购买
                        pay_immediately_flag=True,  # 商家希望立即付款
                        stop_price_comparison_flag=True  # 商家希望停止比价
                    )
                return False, f"商家拒绝报价，建议价格: {suggested_price:.2f}", suggested_price, suggested_conditions
        
        else:  # merchant
            # 用户评估商家报价
            user_max_price = session.initial_user_price
            
            # 考虑谈判过程中的让步
            concession_factor = 1.0 + (session.current_round * 0.02)  # 每轮可以接受更高价格
            user_max_price *= concession_factor
            
            # 如果报价包含条件，根据条件进一步调整可接受价格
            # 商家提出的条件对用户有利（如可以等待、支付订金），用户可以接受更高的价格
            if offer.conditions:
                condition_adjustment = offer.conditions.calculate_price_adjustment(user_max_price)
                # 条件调整系数 < 1.0 表示可以降价，但这是对用户的价格上限
                # 如果商家提出条件（对用户有利），用户应该能接受更高的价格
                # 所以我们需要反向调整：如果条件对用户有利，提高用户可接受的价格上限
                # 但 calculate_price_adjustment 返回的是降价系数，所以我们需要用 1/系数 来提高上限
                if condition_adjustment < 1.0:
                    # 条件对用户有利，提高用户可接受的价格上限
                    user_max_price /= condition_adjustment
            
            if offer.price <= user_max_price:
                # 接受报价
                session.status = NegotiationStatus.AGREED
                session.agreed_price = offer.price
                session.agreed_conditions = offer.conditions
                condition_msg = f"，条件: {offer.conditions.to_dict()}" if offer.conditions else ""
                return True, f"用户接受商家报价: {offer.price:.2f}{condition_msg}", offer.price, offer.conditions
            else:
                # 拒绝，建议新价格和条件
                suggested_price = (user_max_price + offer.price) / 2
                # 如果商家提出了条件，用户可以根据自身情况提出反条件
                suggested_conditions = None
                if offer.conditions:
                    # 用户可以根据自身因素提出条件
                    suggested_conditions = NegotiationConditions(
                        can_wait=True,
                        wait_duration_hours=24.0,  # 可以等待24小时
                        can_pay_deposit=True,
                        deposit_amount=suggested_price * 0.3  # 支付30%订金
                    )
                return False, f"用户拒绝报价，建议价格: {suggested_price:.2f}", suggested_price, suggested_conditions
    
    def negotiate_round(
        self,
        session_id: str
    ) -> Dict[str, Any]:
        """
        执行一轮谈判
        
        谈判过程包含5个步骤：
        1. 初始报价：双方根据各自因素计算初始价格
        2. 多轮谈判：每轮根据对方报价和自身因素调整价格
        3. 让步策略：每轮可以适当让步（用户提高报价，商家降低报价）
        4. 达成协议：当价格差距小于5%时，自动达成协议
        5. 均衡点：找到双方都能接受的最优价格
        
        Args:
            session_id: 会话ID
            
        Returns:
            谈判结果
        """
        if session_id not in self.sessions:
            return {
                "success": False,
                "error": "谈判会话不存在"
            }
        
        session = self.sessions[session_id]
        
        if session.status != NegotiationStatus.IN_PROGRESS:
            return {
                "success": False,
                "error": f"谈判会话状态不允许继续: {session.status.value}"
            }
        
        # 获取最新报价
        if len(session.offers) < 2:
            return {
                "success": False,
                "error": "初始报价不足"
            }
        
        last_offer = session.offers[-1]
        previous_offer = session.offers[-2] if len(session.offers) >= 2 else None
        
        # 评估最新报价（考虑价格和条件）
        accepted, message, suggested_price, suggested_conditions = self.evaluate_offer(session_id, last_offer)
        
        if accepted:
            result = {
                "success": True,
                "status": "agreed",
                "agreed_price": session.agreed_price,
                "message": message,
                "round": session.current_round
            }
            if session.agreed_conditions:
                result["agreed_conditions"] = session.agreed_conditions.to_dict()
            return result
        
        # 步骤2-3: 多轮谈判和让步策略
        # 如果未接受，计算下一轮报价（根据对方报价和自身因素调整价格）
        if last_offer.party == "user":
            # 商家需要回应 - 让步策略：商家降低报价
            next_party = "merchant"
            if suggested_price:
                next_price = suggested_price
            else:
                # 计算商家新报价（稍微降低，体现让步）
                next_price = session.merchant_factors.base_cost * 1.15  # 15%利润
        else:
            # 用户需要回应 - 让步策略：用户提高报价
            next_party = "user"
            if suggested_price:
                next_price = suggested_price
            else:
                # 计算用户新报价（稍微提高，体现让步）
                next_price = session.initial_user_price * 1.05
        
        # 步骤4: 达成协议 - 当价格差距小于5%时，自动达成协议
        price_gap = abs(last_offer.price - (previous_offer.price if previous_offer else session.initial_user_price))
        avg_price = (last_offer.price + (previous_offer.price if previous_offer else session.initial_user_price)) / 2
        
        if price_gap / avg_price < 0.05:  # 差距小于5%
            # 步骤5: 均衡点 - 找到双方都能接受的最优价格（取中间价）
            agreed_price = (last_offer.price + (previous_offer.price if previous_offer else session.initial_user_price)) / 2
            session.status = NegotiationStatus.AGREED
            session.agreed_price = agreed_price
            
            return {
                "success": True,
                "status": "agreed",
                "agreed_price": agreed_price,
                "message": f"价格差距小于5%，达成协议: {agreed_price:.2f}",
                "round": session.current_round
            }
        
        result = {
            "success": True,
            "status": "in_progress",
            "last_offer": {
                "party": last_offer.party,
                "price": last_offer.price
            },
            "suggested_price": suggested_price,
            "next_party": next_party,
            "message": message,
            "round": session.current_round
        }
        
        # 如果建议了条件，添加到结果中
        if suggested_conditions:
            result["suggested_conditions"] = suggested_conditions.to_dict()
        
        # 如果当前报价包含条件，也添加到结果中
        if last_offer.conditions:
            result["last_offer"]["conditions"] = last_offer.conditions.to_dict()
        
        return result
    
    def get_session(self, session_id: str) -> Optional[NegotiationSession]:
        """获取谈判会话"""
        return self.sessions.get(session_id)
    
    def get_negotiation_result(self, session_id: str) -> Dict[str, Any]:
        """获取谈判结果"""
        if session_id not in self.sessions:
            return {
                "success": False,
                "error": "谈判会话不存在"
            }
        
        session = self.sessions[session_id]
        
        return {
            "success": True,
            "session_id": session_id,
            "status": session.status.value,
            "agreed_price": session.agreed_price,
            "initial_user_price": session.initial_user_price,
            "initial_merchant_price": session.initial_merchant_price,
            "rounds": session.current_round,
            "offers": [
                {
                    "party": offer.party,
                    "price": offer.price,
                    "reasoning": offer.reasoning,
                    "timestamp": offer.timestamp
                }
                for offer in session.offers
            ]
        }
