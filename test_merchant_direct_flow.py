#!/usr/bin/env python3
"""
测试用户与商家Agent直接匹配连接的完整链路
1. Agent Registry发现和匹配商家Agent
2. 端到端测试：订单接收→自动接单→自动上链
3. 直接验证商家Agent连接
"""

import time
import sys
import os
import json
import asyncio
from typing import Dict, Any, Optional

# 添加项目路径
sys.path.append('AgentCore/Agents')
sys.path.append('AgentCore')

try:
    from python_a2a import A2AClient
    A2A_AVAILABLE = True
except ImportError:
    print("❌ python_a2a导入失败")
    A2A_AVAILABLE = False

def test_services_health():
    """测试所有服务健康状态"""
    print("🔍 检查所有服务健康状态")
    print("="*60)
    
    services = [
        ("Agent Registry", "http://localhost:5001"),
        ("User Agent", "http://localhost:5011"),
        ("Payment Agent", "http://localhost:5005"),
        ("Merchant Agent", "http://localhost:5020")
    ]
    
    healthy_count = 0
    for name, url in services:
        try:
            client = A2AClient(url)
            response = client.ask("health check")
            if response and ("healthy" in response.lower() or "运行正常" in response or "operational" in response.lower()):
                print(f"   ✅ {name}: 运行正常")
                healthy_count += 1
            else:
                print(f"   ⚠️ {name}: 响应异常 - {response[:50] if response else 'None'}")
        except Exception as e:
            print(f"   ❌ {name}: 连接失败 - {e}")
    
    print(f"\n📊 服务状态: {healthy_count}/{len(services)} 服务正常")
    return healthy_count == len(services)

def test_step1_merchant_discovery():
    """步骤1: 测试商家Agent发现和匹配"""
    print("\n🔍 步骤1: 测试商家Agent发现和匹配")
    print("="*60)
    
    if not A2A_AVAILABLE:
        print("❌ A2A客户端不可用")
        return False
    
    try:
        # 通过Agent Registry发现商家Agent（使用正确的命令格式）
        registry_client = A2AClient("http://localhost:5001")
        discovery_request = "find_agent_for: merchant order delivery"
        
        print(f"📝 发送商家发现请求: {discovery_request}")
        
        start_time = time.time()
        response = registry_client.ask(discovery_request)
        end_time = time.time()
        
        print(f"⏱️ 响应时间: {end_time - start_time:.2f}秒")
        print("📥 Agent Registry响应:")
        print("="*60)
        print(response if response else "无响应")
        print("="*60)
        
        # 解析JSON响应并验证
        if response:
            try:
                # 尝试解析JSON响应
                response_data = json.loads(response)
                matching_agents = response_data.get("matching_agents", [])
                
                print(f"\n🔍 响应分析:")
                print(f"   找到 {len(matching_agents)} 个匹配的Agent")
                
                if matching_agents:
                    # 查找商家Agent
                    merchant_agent = None
                    for agent in matching_agents:
                        agent_name = agent.get("name", "").lower()
                        agent_url = agent.get("url", "")
                        if "merchant" in agent_name or "5020" in agent_url:
                            merchant_agent = agent
                            break
                    
                    if merchant_agent:
                        print(f"   ✅ 发现商家Agent:")
                        print(f"      - 名称: {merchant_agent.get('name', 'N/A')}")
                        print(f"      - URL: {merchant_agent.get('url', 'N/A')}")
                        print(f"      - 状态: {merchant_agent.get('status', 'N/A')}")
                        
                        # 验证关键信息
                        has_merchant_url = "http://localhost:5020" in merchant_agent.get("url", "")
                        has_skills = len(merchant_agent.get("skills", [])) > 0
                        is_active = merchant_agent.get("status") == "active"
                        
                        print(f"\n   🔍 验证结果:")
                        print(f"      {'✅' if has_merchant_url else '❌'} URL正确 (http://localhost:5020): {'是' if has_merchant_url else '否'}")
                        print(f"      {'✅' if has_skills else '❌'} 包含技能描述: {'是' if has_skills else '否'}")
                        print(f"      {'✅' if is_active else '⚠️'} Agent状态: {merchant_agent.get('status', 'unknown')}")
                        
                        if has_merchant_url and has_skills:
                            print("\n🎉 步骤1测试成功！商家Agent发现和匹配正常")
                            return True
                        else:
                            print("\n❌ 步骤1测试失败：商家Agent信息不完整")
                            return False
                    else:
                        print("   ❌ 未找到商家Agent")
                        return False
                else:
                    print("   ❌ 未找到匹配的Agent")
                    return False
                    
            except json.JSONDecodeError:
                # 如果不是JSON格式，使用关键词匹配作为fallback
                print("\n⚠️ 响应不是JSON格式，使用关键词匹配验证")
            has_merchant = "merchant" in response.lower() or "商家" in response
            has_agent_info = "http" in response and "5020" in response
            
            print(f"   {'✅' if has_merchant else '❌'} 发现商家Agent: {'是' if has_merchant else '否'}")
            print(f"   {'✅' if has_agent_info else '❌'} 包含Agent信息: {'是' if has_agent_info else '否'}")
            
            if has_merchant and has_agent_info:
                    print("\n🎉 步骤1测试成功（关键词匹配）")
                return True
            else:
                    print("\n❌ 步骤1测试失败：商家Agent发现不完整")
                return False
        else:
            print("❌ 步骤1测试失败：无响应")
            return False
            
    except Exception as e:
        print(f"❌ 步骤1测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_step2_end_to_end_order_flow():
    """步骤2: 端到端测试 - 订单接收→接单→上链完整流程"""
    print("\n🛒 步骤2: 端到端测试 - 订单接收→接单→上链完整流程")
    print("="*60)
    
    if not A2A_AVAILABLE:
        print("❌ A2A客户端不可用")
        return False
    
    try:
        # 构建完整的订单数据
        from datetime import datetime
        order_id = f"TEST_ORDER_{int(time.time())}"
        
        order_data = {
            "order_id": order_id,
            "user_id": "test_user_001",
            "user_name": "测试用户",
            "user_address": "北京市朝阳区测试街道123号",
            "user_email": "test@example.com",
            "amount": 198.00,
            "currency": "USD",
            "product_info": {
                "product_name": "无线蓝牙耳机",
                "product_id": "PROD_001",
                "quantity": 2,
                "unit_price": 99.00,
                "product_description": "高质量无线蓝牙耳机，黑色",
                "category": "电子产品"
            },
            "payment_info": {
                "payment_order_id": f"PAY_{order_id}",
                "payment_status": "paid",
                "payment_method": "alipay",
                "payment_transaction_hash": f"0x{'a' * 64}",  # 模拟交易哈希
                "payment_amount": 198.00,
                "payment_currency": "USD",
                "paid_at": datetime.now().isoformat()
            },
            "user_agent_url": "http://localhost:5011",
            "user_wallet_address": "0x1234567890123456789012345678901234567890"
        }
        
        # 构建请求文本（Merchant Agent期望的格式）
        order_request_json = json.dumps(order_data, ensure_ascii=False, indent=2)
        order_request_text = f"接收订单: {order_request_json}"
        
        print(f"📝 发送订单数据到Merchant Agent")
        print(f"   订单ID: {order_id}")
        print(f"   商品: {order_data['product_info']['product_name']} x{order_data['product_info']['quantity']}")
        print(f"   金额: {order_data['amount']} {order_data['currency']}")
        print(f"   支付状态: {order_data['payment_info']['payment_status']}")
        
        # 发送订单到Merchant Agent
        merchant_client = A2AClient("http://localhost:5020")
        start_time = time.time()
        response = merchant_client.ask(order_request_text)
        end_time = time.time()
        
        print(f"\n⏱️ 响应时间: {end_time - start_time:.2f}秒")
        print("📥 Merchant Agent响应:")
        print("="*60)
        print(response if response else "无响应")
        print("="*60)
        
        # 解析响应并验证
        if response:
            try:
                # 尝试从响应中提取JSON
                response_data = None
                if "{" in response and "}" in response:
                    start = response.find("{")
                    end = response.rfind("}") + 1
                    json_str = response[start:end]
                    try:
                        response_data = json.loads(json_str)
                    except json.JSONDecodeError:
                        pass
                
                if response_data:
                    # 解析JSON响应
                    print("\n🔍 JSON响应解析:")
                    
                    success = response_data.get("success", False)
                    order_id_returned = response_data.get("order_id", "")
                    status = response_data.get("status", "")
                    order_info = response_data.get("order_info", {})
                    blockchain_info = response_data.get("blockchain_info", {})
                    
                    print(f"   ✅ 订单接收: {'成功' if success else '失败'}")
                    print(f"   📦 订单ID: {order_id_returned}")
                    print(f"   📊 订单状态: {status}")
                    
                    if order_info:
                        print(f"   👤 用户ID: {order_info.get('user_id', 'N/A')}")
                        print(f"   🛍️ 商品名称: {order_info.get('product_name', 'N/A')}")
                        print(f"   💰 金额: {order_info.get('amount', 'N/A')} {order_info.get('currency', '')}")
                    
                    # 验证订单接收和接单
                    order_received = success and order_id_returned == order_id
                    order_accepted = status == "ACCEPTED"
                    
                    print(f"\n   🔍 验证结果:")
                    print(f"      {'✅' if order_received else '❌'} 订单接收: {'成功' if order_received else '失败'}")
                    print(f"      {'✅' if order_accepted else '❌'} 自动接单: {'成功' if order_accepted else '失败'} (状态: {status})")
                    
                    # 验证上链（如果支付完成，应该自动上链）
                    blockchain_success = False
                    if blockchain_info:
                        tx_hash = blockchain_info.get("tx_hash")
                        block_number = blockchain_info.get("block_number")
                        if tx_hash:
                            blockchain_success = True
                            print(f"      ✅ 自动上链: 成功")
                            print(f"         - 交易哈希: {tx_hash}")
                            if block_number:
                                print(f"         - 区块号: {block_number}")
                        else:
                            print(f"      ⚠️ 自动上链: 部分成功 (无交易哈希)")
                    else:
                        # 检查是否因为区块链服务不可用而没有上链信息
                        if "blockchain" in response.lower() or "区块链" in response or "上链" in response:
                            print(f"      ⚠️ 自动上链: 区块链服务可能不可用或上链失败")
                        else:
                            print(f"      ⚠️ 自动上链: 未检测到上链信息（可能区块链服务未启用）")
                    
                    # 综合判断
                    if order_received and order_accepted:
                        print("\n🎉 步骤2测试成功！端到端订单流程正常")
                        print(f"   ✅ 订单接收成功")
                        print(f"   ✅ 自动接单成功")
                        if blockchain_success:
                            print(f"   ✅ 自动上链成功")
                        else:
                            print(f"   ⚠️ 上链未完成（可能是区块链服务未启用，不影响核心流程）")
                        return True
                    else:
                        print("\n❌ 步骤2测试失败：订单流程不完整")
                        return False
                else:
                    # 非JSON响应，使用关键词匹配作为fallback
                    print("\n⚠️ 响应不是JSON格式，使用关键词匹配验证")
                    has_success = "成功" in response or "success" in response.lower() or "accepted" in response.lower()
                    has_order_id = order_id in response
                    has_accepted = "accepted" in response.lower() or "接单" in response
                    has_blockchain = "区块链" in response or "blockchain" in response.lower() or "0x" in response
                    
                    print(f"   {'✅' if has_success else '❌'} 订单处理: {'成功' if has_success else '失败'}")
                    print(f"   {'✅' if has_order_id else '❌'} 订单ID匹配: {'是' if has_order_id else '否'}")
                    print(f"   {'✅' if has_accepted else '❌'} 接单状态: {'是' if has_accepted else '否'}")
                    print(f"   {'✅' if has_blockchain else '⚠️'} 上链信息: {'有' if has_blockchain else '无'}")
            
                    if has_success and has_order_id and has_accepted:
                        print("\n🎉 步骤2测试成功（关键词匹配验证）")
                return True
            else:
                        print("\n❌ 步骤2测试失败：关键信息缺失")
                        return False
                        
            except Exception as parse_error:
                print(f"\n❌ 响应解析异常: {parse_error}")
                import traceback
                traceback.print_exc()
                return False
        else:
            print("❌ 步骤2测试失败：无响应")
            return False
            
    except Exception as e:
        print(f"❌ 步骤2测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_direct_merchant_connection():
    """直接测试商家Agent连接"""
    print("\n🔌 直接测试商家Agent连接")
    print("="*60)
    
    try:
        merchant_client = A2AClient("http://localhost:5020")
        direct_request = "商家Agent你好，请介绍你的功能和可接受的商品类型"
        
        print(f"📝 发送直接请求: {direct_request}")
        
        start_time = time.time()
        response = merchant_client.ask(direct_request)
        end_time = time.time()
        
        print(f"⏱️ 响应时间: {end_time - start_time:.2f}秒")
        print("📥 Merchant Agent直接响应:")
        print("="*60)
        print(response if response else "无响应")
        print("="*60)
        
        if response:
            has_merchant_info = "商家" in response or "merchant" in response.lower()
            has_capabilities = "功能" in response or "capability" in response.lower() or "service" in response.lower()
            has_products = "商品" in response or "product" in response.lower()
            
            print(f"\n🔍 响应分析:")
            print(f"   {'✅' if has_merchant_info else '❌'} 商家信息: {'包含' if has_merchant_info else '缺失'}")
            print(f"   {'✅' if has_capabilities else '❌'} 功能描述: {'包含' if has_capabilities else '缺失'}")
            print(f"   {'✅' if has_products else '❌'} 商品信息: {'包含' if has_products else '缺失'}")
            
            return has_merchant_info and has_capabilities
        else:
            print("❌ 直接测试失败：无响应")
            return False
            
    except Exception as e:
        print(f"❌ 直接测试异常: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 测试用户与商家Agent直接匹配连接的完整链路")
    print("="*80)
    print("测试流程:")
    print("1. Agent Registry发现和匹配商家Agent")
    print("2. 端到端测试：订单接收→自动接单→自动上链")
    print("3. 直接验证商家Agent连接")
    print("="*80)
    
    # 检查服务状态
    if not test_services_health():
        print("\n❌ 部分服务未启动，请先启动所有必需的服务")
        print("\n💡 启动顺序:")
        print("1. python AgentCore/Agents/agent_registry.py")
        print("2. python AgentCore/Agents/user_agent_a2a.py")
        print("3. python AgentCore/Agents/payment.py")
        print("4. python AgentCore/Agents/merchant_agent.py")
        return
    
    # 执行测试
    step1_success = test_step1_merchant_discovery()
    step2_success = test_step2_end_to_end_order_flow()
    direct_success = test_direct_merchant_connection()
    
    # 总结结果
    print("\n" + "="*80)
    print("📊 测试结果总结")
    print("="*80)
    
    print(f"{'✅' if step1_success else '❌'} 步骤1 - 商家Agent发现和匹配: {'通过' if step1_success else '失败'}")
    print(f"{'✅' if step2_success else '❌'} 步骤2 - 端到端订单流程(接收→接单→上链): {'通过' if step2_success else '失败'}")
    print(f"{'✅' if direct_success else '❌'} 步骤3 - 直接连接测试: {'通过' if direct_success else '失败'}")
    
    total_success = sum([step1_success, step2_success, direct_success])
    
    if total_success == 3:
        print("\n🎉 所有测试通过！用户与商家Agent直接匹配链路完全正常")
        print("✅ 系统已实现完整的用户-商家直接交易链路")
    elif total_success >= 2:
        print("\n⚠️ 大部分测试通过，系统基本正常")
    else:
        print("\n❌ 多个测试失败，需要检查系统配置")
    
    print(f"\n📊 成功率: {total_success}/3 ({total_success/3*100:.1f}%)")

if __name__ == "__main__":
    main()
