#!/usr/bin/env python3
"""
测试统一支付交易详情接口

测试 get_payment_transaction_details 接口的各种场景：
1. 基本功能测试
2. 不同支付方式组合测试
3. 错误处理测试
4. API接口测试
"""

import asyncio
import json
import sys
import os
import requests
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from AgentCore.Agents.payment_transaction_details import (
    get_payment_transaction_details,
    PaymentTransactionDetailsService,
    PayerInfo,
    PayeeInfo,
    AmountInfo,
    TransactionStatus
)
from AgentCore.Agents.payment_methods import PaymentMethod


class PaymentTransactionDetailsTester:
    """支付交易详情接口测试器"""
    
    def __init__(self):
        self.service = PaymentTransactionDetailsService()
        self.base_url = "http://localhost:5000"
        self.test_results = []
    
    async def test_basic_functionality(self):
        """测试基本功能"""
        print("🧪 测试基本功能...")
        
        test_cases = [
            {
                "name": "支付宝到微信支付转换",
                "order_id": "TEST_ORDER_001",
                "user_payment_method": "alipay",
                "merchant_payment_method": "wechat_pay"
            },
            {
                "name": "相同支付方式（无需转换）",
                "order_id": "TEST_ORDER_002", 
                "user_payment_method": "alipay",
                "merchant_payment_method": "alipay"
            },
            {
                "name": "微信支付到PayPal转换",
                "order_id": "TEST_ORDER_003",
                "user_payment_method": "wechat_pay",
                "merchant_payment_method": "paypal"
            }
        ]
        
        for case in test_cases:
            try:
                print(f"  📋 测试案例: {case['name']}")
                result = await get_payment_transaction_details(
                    case["order_id"],
                    case["user_payment_method"],
                    case["merchant_payment_method"]
                )
                
                success = result.get("success", False)
                self.test_results.append({
                    "test_name": case["name"],
                    "success": success,
                    "result": result,
                    "error": None if success else result.get("error")
                })
                
                if success:
                    print(f"    ✅ 成功")
                    details = result.get("transaction_details", {})
                    print(f"    📊 订单ID: {details.get('order_id')}")
                    print(f"    👤 付款人: {details.get('payer_info', {}).get('user_id')}")
                    print(f"    🏪 收款人: {details.get('payee_info', {}).get('merchant_id')}")
                    print(f"    💰 金额: {details.get('amount_info', {}).get('original_amount')} {details.get('amount_info', {}).get('original_currency')}")
                    print(f"    📅 时间: {details.get('transaction_time')}")
                    print(f"    🔄 状态: {details.get('status')}")
                else:
                    print(f"    ❌ 失败: {result.get('error')}")
                
            except Exception as e:
                print(f"    💥 异常: {e}")
                self.test_results.append({
                    "test_name": case["name"],
                    "success": False,
                    "result": None,
                    "error": str(e)
                })
        
        print()
    
    async def test_error_handling(self):
        """测试错误处理"""
        print("🧪 测试错误处理...")
        
        error_cases = [
            {
                "name": "无效订单ID",
                "order_id": "",
                "user_payment_method": "alipay",
                "merchant_payment_method": "wechat_pay"
            },
            {
                "name": "无效支付方式",
                "order_id": "TEST_ORDER_004",
                "user_payment_method": "invalid_payment",
                "merchant_payment_method": "wechat_pay"
            },
            {
                "name": "缺少支付方式信息",
                "order_id": "TEST_ORDER_005",
                "user_payment_method": None,
                "merchant_payment_method": None
            }
        ]
        
        for case in error_cases:
            try:
                print(f"  📋 测试案例: {case['name']}")
                result = await get_payment_transaction_details(
                    case["order_id"],
                    case["user_payment_method"],
                    case["merchant_payment_method"]
                )
                
                success = result.get("success", False)
                expected_failure = not success
                
                self.test_results.append({
                    "test_name": case["name"],
                    "success": expected_failure,  # 期望失败
                    "result": result,
                    "error": result.get("error") if not success else None
                })
                
                if expected_failure:
                    print(f"    ✅ 正确处理错误: {result.get('error')}")
                else:
                    print(f"    ❌ 应该失败但成功了")
                    
            except Exception as e:
                print(f"    ✅ 正确抛出异常: {e}")
                self.test_results.append({
                    "test_name": case["name"],
                    "success": True,  # 期望抛出异常
                    "result": None,
                    "error": str(e)
                })
        
        print()
    
    def test_api_endpoint(self):
        """测试API接口"""
        print("🧪 测试API接口...")
        
        # 首先检查服务器是否运行
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code != 200:
                print("  ⚠️ 服务器未运行，跳过API测试")
                return
        except requests.exceptions.RequestException:
            print("  ⚠️ 无法连接到服务器，跳过API测试")
            return
        
        api_test_cases = [
            {
                "name": "基本API调用",
                "order_id": "API_TEST_001",
                "params": {
                    "user_payment_method": "alipay",
                    "merchant_payment_method": "wechat_pay"
                }
            },
            {
                "name": "无参数API调用",
                "order_id": "API_TEST_002",
                "params": {}
            }
        ]
        
        for case in api_test_cases:
            try:
                print(f"  📋 测试案例: {case['name']}")
                
                url = f"{self.base_url}/api/orders/{case['order_id']}/transaction-details"
                response = requests.get(url, params=case["params"], timeout=10)
                
                success = response.status_code == 200
                result = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                
                self.test_results.append({
                    "test_name": case["name"],
                    "success": success,
                    "result": result,
                    "error": None if success else f"HTTP {response.status_code}"
                })
                
                if success:
                    print(f"    ✅ API调用成功")
                    data = result
                    if data.get('success'):
                        print(f"    📊 订单ID: {data.get('order_id')}")
                        print(f"    🔄 转换信息: {data.get('conversion_info', {}).get('needs_conversion')}")
                    else:
                        print(f"    ⚠️ 业务逻辑错误: {data.get('error')}")
                else:
                    print(f"    ❌ API调用失败: HTTP {response.status_code}")
                    print(f"    📄 响应: {response.text[:200]}...")
                    
            except Exception as e:
                print(f"    💥 API测试异常: {e}")
                self.test_results.append({
                    "test_name": case["name"],
                    "success": False,
                    "result": None,
                    "error": str(e)
                })
        
        print()
    
    def test_data_structures(self):
        """测试数据结构"""
        print("🧪 测试数据结构...")
        
        try:
            # 测试PayerInfo
            payer = PayerInfo(
                user_id="test_user_001",
                payment_method=PaymentMethod.ALIPAY,
                account_info={"test": "data"}
            )
            print(f"  ✅ PayerInfo创建成功: {payer.user_id}")
            
            # 测试PayeeInfo
            payee = PayeeInfo(
                merchant_id="test_merchant_001",
                payment_method=PaymentMethod.WECHAT_PAY,
                account_info={"test": "data"}
            )
            print(f"  ✅ PayeeInfo创建成功: {payee.merchant_id}")
            
            # 测试AmountInfo
            amount = AmountInfo(
                original_amount=100.0,
                original_currency="USD",
                settled_amount=726.0,
                settled_currency="CNY",
                exchange_rate=7.26
            )
            print(f"  ✅ AmountInfo创建成功: {amount.original_amount} {amount.original_currency}")
            
            # 测试TransactionStatus
            status = TransactionStatus.COMPLETED
            print(f"  ✅ TransactionStatus创建成功: {status.value}")
            
            self.test_results.append({
                "test_name": "数据结构测试",
                "success": True,
                "result": "所有数据结构创建成功",
                "error": None
            })
            
        except Exception as e:
            print(f"    💥 数据结构测试失败: {e}")
            self.test_results.append({
                "test_name": "数据结构测试",
                "success": False,
                "result": None,
                "error": str(e)
            })
        
        print()
    
    def generate_test_report(self):
        """生成测试报告"""
        print("📊 生成测试报告...")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"\n{'='*60}")
        print(f"🧪 支付交易详情接口测试报告")
        print(f"{'='*60}")
        print(f"📈 总测试数: {total_tests}")
        print(f"✅ 通过数: {passed_tests}")
        print(f"❌ 失败数: {failed_tests}")
        print(f"📊 通过率: {passed_tests/total_tests*100:.1f}%")
        print(f"🕐 测试时间: {datetime.now().isoformat()}")
        
        print(f"\n📋 详细结果:")
        for i, result in enumerate(self.test_results, 1):
            status = "✅" if result["success"] else "❌"
            print(f"  {i}. {status} {result['test_name']}")
            if result["error"]:
                print(f"     错误: {result['error']}")
        
        # 保存报告到文件
        report_data = {
            "test_summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "pass_rate": passed_tests/total_tests*100,
                "test_time": datetime.now().isoformat()
            },
            "test_results": self.test_results
        }
        
        report_file = f"test_payment_transaction_details_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            print(f"\n📄 详细报告已保存到: {report_file}")
        except Exception as e:
            print(f"\n⚠️ 保存报告失败: {e}")
        
        print(f"{'='*60}\n")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始支付交易详情接口测试")
        print(f"{'='*60}")
        
        # 运行各项测试
        await self.test_basic_functionality()
        await self.test_error_handling()
        self.test_api_endpoint()
        self.test_data_structures()
        
        # 生成报告
        self.generate_test_report()


async def main():
    """主函数"""
    tester = PaymentTransactionDetailsTester()
    await tester.run_all_tests()


if __name__ == "__main__":
    print("🧪 支付交易详情接口测试工具")
    print("测试 get_payment_transaction_details 接口功能")
    print()
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⚠️ 测试被用户中断")
    except Exception as e:
        print(f"\n💥 测试运行失败: {e}")
        import traceback
        traceback.print_exc()
