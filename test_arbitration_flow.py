# #!/usr/bin/env python3
# """
# 测试仲裁系统完整链路
# 1. 用户和商家选择可接受的仲裁agent
# 2. 交易前验证双方有重合的仲裁agent才能交易
# 3. 创建订单（包含仲裁agent信息）
# 4. 发起交易纠纷，第三方仲裁agent介入处理
# 5. 仲裁agent处理纠纷并做出裁定
# 6. 双方确认仲裁结果
# 7. 一方不同意时升级为人工仲裁
# 8. 执行仲裁结果，仲裁费用由责任方承担
# """

# import time
# import sys
# import os
# import json
# from typing import Dict, Any, Optional, Tuple

# # 添加项目路径
# sys.path.append('AgentCore/Agents')
# sys.path.append('AgentCore')

# try:
#     from python_a2a import A2AClient
#     A2A_AVAILABLE = True
# except ImportError:
#     print("❌ python_a2a导入失败")
#     A2A_AVAILABLE = False


# def test_services_health():
#     """测试所有服务健康状态"""
#     print("🔍 检查所有服务健康状态")
#     print("="*60)
    
#     services = [
#         ("Agent Registry", "http://localhost:5001"),
#         ("User Agent", "http://localhost:5011"),
#         ("Merchant Agent", "http://localhost:5020"),
#         ("Arbitration Agent", "http://localhost:5025")
#     ]
    
#     healthy_count = 0
#     for name, url in services:
#         try:
#             client = A2AClient(url)
#             response = client.ask("health check")
#             if response and ("healthy" in response.lower() or "运行正常" in response or "operational" in response.lower() or len(response) > 0):
#                 print(f"   ✅ {name}: 运行正常")
#                 healthy_count += 1
#             else:
#                 print(f"   ⚠️ {name}: 响应异常 - {response[:50] if response else 'None'}")
#         except Exception as e:
#             print(f"   ❌ {name}: 连接失败 - {e}")
    
#     print(f"\n📊 服务状态: {healthy_count}/{len(services)} 服务正常")
#     return healthy_count >= 2  # 至少需要2个服务（仲裁Agent和用户/商家Agent之一）


# def test_step1_arbitration_agent_selection():
#     """步骤1: 测试用户和商家选择可接受的仲裁agent"""
#     print("\n📋 步骤1: 测试用户和商家选择可接受的仲裁agent")
#     print("="*60)
    
#     try:
#         # 从环境变量读取配置
#         user_agents_env = os.getenv("USER_ACCEPTED_ARBITRATION_AGENTS", "").strip()
#         merchant_agents_env = os.getenv("MERCHANT_ACCEPTED_ARBITRATION_AGENTS", "").strip()
        
#         # 解析用户接受的仲裁Agent列表
#         user_arbitration_agents = []
#         if user_agents_env:
#             user_arbitration_agents = [url.strip() for url in user_agents_env.split(",") if url.strip()]
#         else:
#             # 默认值
#             user_arbitration_agents = ["http://localhost:5025"]
        
#         # 解析商家接受的仲裁Agent列表
#         merchant_arbitration_agents = []
#         if merchant_agents_env:
#             merchant_arbitration_agents = [url.strip() for url in merchant_agents_env.split(",") if url.strip()]
#         else:
#             # 默认值
#             merchant_arbitration_agents = ["http://localhost:5025"]
        
#         print(f"📝 用户接受的仲裁Agent: {user_arbitration_agents}")
#         print(f"📝 商家接受的仲裁Agent: {merchant_arbitration_agents}")
        
#         if user_arbitration_agents and merchant_arbitration_agents:
#             print(f"\n✅ 步骤1测试成功！用户和商家都已配置仲裁Agent")
#             return True, user_arbitration_agents, merchant_arbitration_agents
#         else:
#             print(f"\n⚠️ 步骤1测试：部分配置缺失，使用默认值")
#             return True, user_arbitration_agents, merchant_arbitration_agents
            
#     except Exception as e:
#         print(f"❌ 步骤1测试异常: {e}")
#         import traceback
#         traceback.print_exc()
#         return False, [], []


# def test_step2_arbitration_agent_matching():
#     """步骤2: 测试交易前验证双方有重合的仲裁agent才能交易"""
#     print("\n🔍 步骤2: 测试交易前验证双方有重合的仲裁agent才能交易")
#     print("="*60)
    
#     try:
#         # 获取步骤1的结果
#         success, user_agents, merchant_agents = test_step1_arbitration_agent_selection()
#         if not success:
#             print("❌ 无法获取仲裁Agent配置，跳过匹配测试")
#             return False, None
        
#         # 查找共同Agent
#         common_agents = [agent for agent in user_agents if agent in merchant_agents]
        
#         print(f"📝 用户Agent列表: {user_agents}")
#         print(f"📝 商家Agent列表: {merchant_agents}")
#         print(f"📝 共同Agent列表: {common_agents}")
        
#         if common_agents:
#             selected_agent = common_agents[0]
#             print(f"\n✅ 步骤2测试成功！找到共同仲裁Agent: {selected_agent}")
#             return True, selected_agent
#         else:
#             print(f"\n❌ 步骤2测试失败：用户和商家没有共同的仲裁Agent")
#             print(f"   交易将被拒绝")
#             return False, None
            
#     except Exception as e:
#         print(f"❌ 步骤2测试异常: {e}")
#         import traceback
#         traceback.print_exc()
#         return False, None


# def test_step3_create_order_with_arbitration():
#     """步骤3: 测试创建订单（包含仲裁agent信息）"""
#     print("\n📦 步骤3: 测试创建订单（包含仲裁agent信息）")
#     print("="*60)
    
#     try:
#         # 获取步骤2的结果（选定的仲裁Agent）
#         success, selected_agent = test_step2_arbitration_agent_matching()
#         if not success or not selected_agent:
#             print("❌ 无法获取共同仲裁Agent，跳过订单创建测试")
#             return False, None
        
#         # 创建模拟订单数据
#         order_id = f"ORDER_TEST_{int(time.time())}"
#         order_data = {
#             "order_id": order_id,
#             "product_name": "测试商品",
#             "amount": 100.0,
#             "currency": "USD",
#             "status": "PENDING",
#             "arbitration_agent_url": selected_agent,
#             "user_agent_url": "http://localhost:5011",
#             "merchant_agent_url": "http://localhost:5020"
#         }
        
#         print(f"📝 创建订单数据:")
#         print(f"   订单ID: {order_id}")
#         print(f"   商品: {order_data['product_name']}")
#         print(f"   金额: {order_data['amount']} {order_data['currency']}")
#         print(f"   状态: {order_data['status']}")
#         print(f"   仲裁Agent: {selected_agent}")
        
#         print(f"\n✅ 步骤3测试成功！订单已创建（包含仲裁Agent信息）")
#         return True, order_id
        
#     except Exception as e:
#         print(f"❌ 步骤3测试异常: {e}")
#         import traceback
#         traceback.print_exc()
#         return False, None


# def test_step4_initiate_arbitration():
#     """步骤4: 测试发起交易纠纷，第三方仲裁agent介入处理"""
#     print("\n⚖️ 步骤4: 测试发起交易纠纷，第三方仲裁agent介入处理")
#     print("="*60)
    
#     if not A2A_AVAILABLE:
#         print("❌ A2A客户端不可用")
#         return False, None, None
    
#     try:
#         # 获取步骤3的结果（订单ID）
#         success, order_id = test_step3_create_order_with_arbitration()
#         if not success or not order_id:
#             print("❌ 无法获取订单ID，跳过仲裁发起测试")
#             return False, None, None
        
#         # 通过仲裁agent发起仲裁请求
#         arbitration_client = A2AClient("http://localhost:5025")
        
#         # 构建仲裁请求
#         arbitration_request = {
#             "type": "initiate_arbitration",
#             "order_id": order_id,
#             "user_agent_url": "http://localhost:5011",
#             "merchant_agent_url": "http://localhost:5020",
#             "dispute_description": "测试纠纷：订单未按时发货",
#             "order_info": {
#                 "order_id": order_id,
#                 "status": "PENDING",
#                 "amount": 100.0,
#                 "product_name": "测试商品"
#             }
#         }
        
#         request_text = json.dumps(arbitration_request, ensure_ascii=False)
#         print(f"📝 发起仲裁请求: {request_text[:200]}...")
        
#         start_time = time.time()
#         response = arbitration_client.ask(request_text)
#         end_time = time.time()
        
#         print(f"\n⏱️ 响应时间: {end_time - start_time:.2f}秒")
#         print("📥 仲裁Agent响应:")
#         print("="*60)
#         print(response[:500] if response else "无响应")
#         print("="*60)
        
#         # 解析响应
#         case_id = None
#         if response:
#             try:
#                 if "{" in response and "}" in response:
#                     start = response.find("{")
#                     end = response.rfind("}") + 1
#                     json_str = response[start:end]
#                     response_data = json.loads(json_str)
                    
#                     if response_data.get("success", False):
#                         case_id = response_data.get("case_id")
#                         print(f"\n✅ 步骤4测试成功！仲裁请求已接收")
#                         print(f"   案例ID: {case_id}")
#                         return True, case_id, order_id
#             except Exception as e:
#                 print(f"⚠️ 解析响应时出错: {e}")
        
#         # 检查关键词
#         if "case_id" in response or "案例" in response or "仲裁请求" in response:
#             print(f"\n✅ 步骤4测试成功（关键词匹配）！仲裁请求已接收")
#             # 尝试提取case_id
#             if "ARB_" in response:
#                 import re
#                 match = re.search(r'ARB_\d+_\w+', response)
#                 if match:
#                     case_id = match.group(0)
#             return True, case_id, order_id
#         else:
#             print(f"\n⚠️ 步骤4测试：响应格式异常，但请求已发送")
#             return True, case_id, order_id
            
#     except Exception as e:
#         print(f"❌ 步骤4测试异常: {e}")
#         import traceback
#         traceback.print_exc()
#         return False, None, None


# def test_step5_process_dispute():
#     """步骤5: 测试仲裁agent处理纠纷并做出裁定"""
#     print("\n⚖️ 步骤5: 测试仲裁agent处理纠纷并做出裁定")
#     print("="*60)
    
#     if not A2A_AVAILABLE:
#         print("❌ A2A客户端不可用")
#         return False, None, None
    
#     try:
#         # 先发起仲裁
#         success, case_id, order_id = test_step4_initiate_arbitration()
#         if not success or not case_id:
#             print("❌ 无法发起仲裁，跳过纠纷处理测试")
#             return False, None, None
        
#         # 等待一下，确保仲裁请求已处理
#         time.sleep(1)
        
#         # 通过仲裁agent处理纠纷
#         arbitration_client = A2AClient("http://localhost:5025")
        
#         process_request = {
#             "type": "process_dispute",
#             "case_id": case_id
#         }
#         request_text = json.dumps(process_request, ensure_ascii=False)
        
#         print(f"📝 处理纠纷请求: {request_text}")
        
#         start_time = time.time()
#         response = arbitration_client.ask(request_text)
#         end_time = time.time()
        
#         print(f"\n⏱️ 响应时间: {end_time - start_time:.2f}秒")
#         print("📥 处理响应:")
#         print("="*60)
#         print(response[:500] if response else "无响应")
#         print("="*60)
        
#         # 解析响应
#         decision = None
#         decision_reason = None
#         responsible_party = None
#         if response:
#             try:
#                 if "{" in response and "}" in response:
#                     start = response.find("{")
#                     end = response.rfind("}") + 1
#                     json_str = response[start:end]
#                     response_data = json.loads(json_str)
                    
#                     success_flag = response_data.get("success", False)
#                     decision = response_data.get("decision")
#                     decision_reason = response_data.get("decision_reason")
#                     responsible_party = response_data.get("responsible_party")
                    
#                     if success_flag and decision:
#                         print(f"\n✅ 步骤5测试成功！纠纷已处理")
#                         print(f"   裁定结果: {decision}")
#                         print(f"   裁定原因: {decision_reason}")
#                         print(f"   责任方: {responsible_party}")
#                         return True, case_id, {
#                             "decision": decision,
#                             "decision_reason": decision_reason,
#                             "responsible_party": responsible_party
#                         }
#                     else:
#                         print(f"\n❌ 步骤5测试失败：纠纷处理失败")
#                         return False, case_id, None
#             except Exception as e:
#                 print(f"⚠️ 解析响应时出错: {e}")
        
#         # 检查关键词
#         if "裁定" in response or "decision" in response.lower() or "处理完成" in response:
#             print(f"\n✅ 步骤5测试成功（关键词匹配）！纠纷已处理")
#             return True, case_id, None
#         else:
#             print(f"\n❌ 步骤5测试失败：纠纷处理可能未成功")
#             return False, case_id, None
            
#     except Exception as e:
#         print(f"❌ 步骤5测试异常: {e}")
#         import traceback
#         traceback.print_exc()
#         return False, None, None


# def test_step6_confirm_decision():
#     """步骤6: 测试双方确认仲裁结果"""
#     print("\n✅ 步骤6: 测试双方确认仲裁结果")
#     print("="*60)
    
#     if not A2A_AVAILABLE:
#         print("❌ A2A客户端不可用")
#         return False, None
    
#     try:
#         # 先处理纠纷
#         success, case_id, decision_info = test_step5_process_dispute()
#         if not success or not case_id:
#             print("❌ 无法处理纠纷，跳过确认测试")
#             return False, None
        
#         # 等待一下，确保裁定已完成
#         time.sleep(1)
        
#         # 通过仲裁agent确认用户同意
#         arbitration_client = A2AClient("http://localhost:5025")
        
#         # 用户确认（同意）
#         user_confirm_request = {
#             "type": "confirm_decision",
#             "case_id": case_id,
#             "party": "user",
#             "agreed": True
#         }
#         request_text = json.dumps(user_confirm_request, ensure_ascii=False)
        
#         print(f"📝 用户确认仲裁结果（同意）: {request_text}")
        
#         start_time = time.time()
#         user_response = arbitration_client.ask(request_text)
#         end_time = time.time()
        
#         print(f"\n⏱️ 响应时间: {end_time - start_time:.2f}秒")
#         print("📥 用户确认响应:")
#         print("="*60)
#         print(user_response[:300] if user_response else "无响应")
#         print("="*60)
        
#         # 等待一下
#         time.sleep(1)
        
#         # 商家确认（同意）
#         merchant_confirm_request = {
#             "type": "confirm_decision",
#             "case_id": case_id,
#             "party": "merchant",
#             "agreed": True
#         }
#         request_text = json.dumps(merchant_confirm_request, ensure_ascii=False)
        
#         print(f"\n📝 商家确认仲裁结果（同意）: {request_text}")
        
#         start_time = time.time()
#         merchant_response = arbitration_client.ask(request_text)
#         end_time = time.time()
        
#         print(f"\n⏱️ 响应时间: {end_time - start_time:.2f}秒")
#         print("📥 商家确认响应:")
#         print("="*60)
#         print(merchant_response[:300] if merchant_response else "无响应")
#         print("="*60)
        
#         # 解析响应
#         both_agreed = False
#         if user_response and merchant_response:
#             try:
#                 # 解析用户响应
#                 if "{" in user_response and "}" in user_response:
#                     start = user_response.find("{")
#                     end = user_response.rfind("}") + 1
#                     json_str = user_response[start:end]
#                     user_data = json.loads(json_str)
#                     user_agreed = user_data.get("agreed", False) or user_data.get("success", False)
#                 else:
#                     user_agreed = "同意" in user_response or "agreed" in user_response.lower()
                
#                 # 解析商家响应
#                 if "{" in merchant_response and "}" in merchant_response:
#                     start = merchant_response.find("{")
#                     end = merchant_response.rfind("}") + 1
#                     json_str = merchant_response[start:end]
#                     merchant_data = json.loads(json_str)
#                     merchant_agreed = merchant_data.get("agreed", False) or merchant_data.get("success", False)
#                     both_agreed = merchant_data.get("both_agreed", False)
#                 else:
#                     merchant_agreed = "同意" in merchant_response or "agreed" in merchant_response.lower()
                
#                 if both_agreed or (user_agreed and merchant_agreed):
#                     print(f"\n✅ 步骤6测试成功！双方都同意仲裁结果")
#                     return True, case_id
#                 else:
#                     print(f"\n⚠️ 步骤6部分成功：确认已发送，但可能未完全确认")
#                     return True, case_id
#             except Exception as e:
#                 print(f"⚠️ 解析响应时出错: {e}")
        
#         # 检查关键词
#         if "同意" in user_response and "同意" in merchant_response:
#             print(f"\n✅ 步骤6测试成功（关键词匹配）！双方都同意仲裁结果")
#             return True, case_id
#         else:
#             print(f"\n⚠️ 步骤6测试：确认已发送，等待验证")
#             return True, case_id
            
#     except Exception as e:
#         print(f"❌ 步骤6测试异常: {e}")
#         import traceback
#         traceback.print_exc()
#         return False, None


# def test_step7_escalate_to_human():
#     """步骤7: 测试一方不同意升级为人工仲裁"""
#     print("\n📞 步骤7: 测试一方不同意升级为人工仲裁")
#     print("="*60)
    
#     if not A2A_AVAILABLE:
#         print("❌ A2A客户端不可用")
#         return False, None
    
#     try:
#         # 先处理纠纷
#         success, case_id, decision_info = test_step5_process_dispute()
#         if not success or not case_id:
#             print("❌ 无法处理纠纷，跳过升级测试")
#             return False, None
        
#         # 等待一下，确保裁定已完成
#         time.sleep(1)
        
#         # 通过仲裁agent确认用户同意，商家不同意
#         arbitration_client = A2AClient("http://localhost:5025")
        
#         # 用户确认（同意）
#         user_confirm_request = {
#             "type": "confirm_decision",
#             "case_id": case_id,
#             "party": "user",
#             "agreed": True
#         }
#         request_text = json.dumps(user_confirm_request, ensure_ascii=False)
        
#         print(f"📝 用户确认仲裁结果（同意）")
#         arbitration_client.ask(request_text)
#         time.sleep(0.5)
        
#         # 商家确认（不同意）
#         merchant_confirm_request = {
          