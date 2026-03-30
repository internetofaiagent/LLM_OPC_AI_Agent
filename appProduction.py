from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
import traceback
from datetime import datetime
import logging
import threading
import time
import re
import subprocess
import atexit
import signal
from typing import Dict, Any, Optional, List
from enum import Enum
import asyncio
import nest_asyncio
import uuid

# 导入砍价算法相关模块
from negotiation.negotiation_game import NegotiationGame, UserFactors, MerchantFactors
from negotiation.user_agent_negotiation import UserAgentNegotiation
from negotiation.merchant_agent_negotiation import MerchantAgentNegotiation

# 设置nest_asyncio以支持嵌套事件循环
nest_asyncio.apply()

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

# Agent服务器进程管理
class AgentServerManager:
    """Agent服务器进程管理器"""
    
    def __init__(self):
        self.agent_processes = {}
        self.agent_configs = {
            "user_agent": {
                "script": "AgentCore/Society/user_agent_a2a.py",
                "port": 5011,
                "env_var": "AMAZON_A2A_PORT"  # user_agent_a2a.py期望这个环境变量
            },
            "payment_agent": {
                "script": "AgentCore/Society/payment.py", 
                "port": 5005,
                "env_var": "ALIPAY_A2A_PORT"
            },
            "amazon_agent": {
                "script": "AgentCore/Society/a2a amazon agent.py",
                "port": 5012,
                "env_var": "AMAZON_SHOPPING_A2A_PORT"
            }
        }
        
        # 注册退出处理
        atexit.register(self.shutdown_all_agents)
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """信号处理器"""
        print(f"\n🛑 收到信号 {signum}，正在关闭所有Agent服务器...")
        self.shutdown_all_agents()
        sys.exit(0)
    
    def start_agent(self, agent_name: str) -> bool:
        """启动单个Agent服务器"""
        try:
            config = self.agent_configs[agent_name]
            script_path = os.path.join(os.path.dirname(__file__), config["script"])
            
            if not os.path.exists(script_path):
                print(f"❌ Agent脚本不存在: {script_path}")
                return False
            
            # 设置环境变量 - 添加更完整的环境变量
            env = os.environ.copy()
            env[config["env_var"]] = str(config["port"])
            
            # 确保必要的环境变量存在
            if not env.get('MODELSCOPE_SDK_TOKEN'):
                env['MODELSCOPE_SDK_TOKEN'] = 'ms-8fa443fb-2162-45da-b88d-d7d3582e4ad8'  # 使用有效的密钥
                print(f"🔧 为 {agent_name} 设置MODELSCOPE_SDK_TOKEN")
            
            if not env.get('FEWSATS_API_KEY'):
                env['FEWSATS_API_KEY'] = '3q-t95sj95DywRNY4v4QsShXfyS1Gs4uvYRnwipK4Hg'
                print(f"🔧 为 {agent_name} 设置FEWSATS_API_KEY")
            
            # 关键修复：设置UTF-8编码，解决Windows GBK编码无法显示emoji的问题
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONLEGACYWINDOWSSTDIO'] = '1'  # Windows兼容性
            print(f"🔧 为 {agent_name} 设置UTF-8编码环境")
            
            # 设置正确的工作目录
            working_dir = os.path.dirname(__file__)
            
            print(f"🚀 启动 {agent_name} 服务器...")
            print(f"   📁 工作目录: {working_dir}")
            print(f"   📄 脚本路径: {script_path}")
            print(f"   🌐 端口: {config['port']}")
            print(f"   🔧 环境变量: {config['env_var']}={config['port']}")
            
            # 启动进程 - 设置正确的工作目录和编码
            process = subprocess.Popen(
                [sys.executable, script_path],
                env=env,
                cwd=working_dir,  # 设置工作目录
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True,
                encoding='utf-8',  # 明确指定UTF-8编码
                errors='replace'   # 遇到编码错误时替换为占位符而不是崩溃
            )
            
            self.agent_processes[agent_name] = {
                "process": process,
                "port": config["port"],
                "script": script_path,
                "working_dir": working_dir
            }
            
            # 启动日志监控线程 - 同时监控stdout和stderr
            stdout_thread = threading.Thread(
                target=self._monitor_agent_stdout,
                args=(agent_name, process),
                daemon=True
            )
            stdout_thread.start()
            
            stderr_thread = threading.Thread(
                target=self._monitor_agent_stderr,
                args=(agent_name, process),
                daemon=True
            )
            stderr_thread.start()
            
            # 等待一小段时间检查进程是否立即退出
            time.sleep(1)
            if process.poll() is not None:
                print(f"❌ {agent_name} 进程立即退出 (退出码: {process.returncode})")
                # 读取stderr获取错误信息
                stderr_output = process.stderr.read()
                if stderr_output:
                    print(f"❌ {agent_name} 错误输出:")
                    for line in stderr_output.strip().split('\n'):
                        print(f"   {line}")
                return False
            
            print(f"✅ {agent_name} 服务器启动成功 (PID: {process.pid})")
            return True
            
        except Exception as e:
            print(f"❌ 启动 {agent_name} 失败: {e}")
            import traceback
            print(f"详细错误: {traceback.format_exc()}")
            return False
    
    def _monitor_agent_stdout(self, agent_name: str, process: subprocess.Popen):
        """监控Agent标准输出"""
        try:
            while process.poll() is None:
                output = process.stdout.readline()
                if output:
                    print(f"[{agent_name}] {output.strip()}")
        except Exception as e:
            print(f"⚠️ {agent_name} stdout监控异常: {e}")
    
    def _monitor_agent_stderr(self, agent_name: str, process: subprocess.Popen):
        """监控Agent错误输出"""
        try:
            while process.poll() is None:
                error = process.stderr.readline()
                if error:
                    print(f"[{agent_name}] ❌ {error.strip()}")
        except Exception as e:
            print(f"⚠️ {agent_name} stderr监控异常: {e}")
    
    def start_all_agents(self) -> Dict[str, bool]:
        """启动所有Agent服务器"""
        results = {}
        
        print("🤖 开始逐个启动Agent服务器...")
        for i, agent_name in enumerate(self.agent_configs.keys(), 1):
            print(f"\n📍 [{i}/{len(self.agent_configs)}] 启动 {agent_name}...")
            results[agent_name] = self.start_agent(agent_name)
            
            if results[agent_name]:
                print(f"✅ {agent_name} 启动成功，等待稳定...")
            else:
                print(f"❌ {agent_name} 启动失败")
            
            # 增加启动间隔，让每个Agent有足够时间初始化
            if i < len(self.agent_configs):
                print(f"⏳ 等待 5 秒后启动下一个Agent...")
                time.sleep(5)
        
        print(f"\n📊 启动结果总览:")
        for agent_name, success in results.items():
            status = "✅ 成功" if success else "❌ 失败"
            print(f"   {agent_name}: {status}")
        
        return results
    
    def check_agent_health(self, agent_name: str, timeout: int = 10) -> bool:
        """检查Agent服务器健康状态"""
        if agent_name not in self.agent_processes:
            return False
            
        process_info = self.agent_processes[agent_name]
        process = process_info["process"]
        port = process_info["port"]
        
        # 检查进程是否运行
        if process.poll() is not None:
            print(f"⚠️ {agent_name} 进程已退出 (退出码: {process.returncode})")
            return False
        
        # 检查端口是否可访问
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex(('localhost', port))
            sock.close()
            return result == 0
        except Exception as e:
            print(f"⚠️ 检查 {agent_name} 端口失败: {e}")
            return False
    
    def wait_for_agents_ready(self, timeout: int = 120) -> Dict[str, bool]:
        """等待所有Agent服务器就绪"""
        print("\n⏳ 等待Agent服务器完全启动...")
        start_time = time.time()
        ready_status = {}
        check_count = 0
        
        while time.time() - start_time < timeout:
            check_count += 1
            print(f"\n🔍 第 {check_count} 次检查Agent状态...")
            
            all_ready = True
            
            for agent_name in self.agent_configs.keys():
                if agent_name not in ready_status or not ready_status[agent_name]:
                    # 首先检查进程是否还在运行
                    if agent_name in self.agent_processes:
                        process = self.agent_processes[agent_name]["process"]
                        if process.poll() is not None:
                            print(f"❌ {agent_name} 进程已退出 (退出码: {process.returncode})")
                            ready_status[agent_name] = False
                            all_ready = False
                            continue
                    
                    # 检查网络健康状态
                    is_ready = self.check_agent_health(agent_name, timeout=10)
                    ready_status[agent_name] = is_ready
                    
                    if is_ready:
                        print(f"✅ {agent_name} 服务器就绪")
                    else:
                        print(f"⏳ {agent_name} 尚未就绪...")
                        all_ready = False
                else:
                    print(f"✅ {agent_name} 已就绪")
            
            if all_ready:
                print("\n🎉 所有Agent服务器已就绪！")
                return ready_status
            
            print("⏳ 等待 8 秒后重新检查...")
            time.sleep(8)
        
        print(f"\n⚠️ 等待超时 ({timeout}秒)，部分Agent服务器可能未完全启动")
        return ready_status
    
    def shutdown_agent(self, agent_name: str):
        """关闭单个Agent服务器"""
        if agent_name in self.agent_processes:
            process_info = self.agent_processes[agent_name]
            process = process_info["process"]
            
            try:
                print(f"🛑 正在关闭 {agent_name} 服务器...")
                process.terminate()
                
                # 等待进程正常退出
                try:
                    process.wait(timeout=10)
                    print(f"✅ {agent_name} 服务器已正常关闭")
                except subprocess.TimeoutExpired:
                    print(f"⚠️ {agent_name} 强制关闭...")
                    process.kill()
                    process.wait()
                    print(f"✅ {agent_name} 服务器已强制关闭")
                    
            except Exception as e:
                print(f"❌ 关闭 {agent_name} 失败: {e}")
            
            del self.agent_processes[agent_name]
    
    def shutdown_all_agents(self):
        """关闭所有Agent服务器"""
        if not self.agent_processes:
            return
            
        print("🛑 正在关闭所有Agent服务器...")
        
        for agent_name in list(self.agent_processes.keys()):
            self.shutdown_agent(agent_name)
        
        print("✅ 所有Agent服务器已关闭")
    
    def get_agent_status(self) -> Dict[str, Any]:
        """获取所有Agent状态"""
        status = {}
        
        for agent_name, config in self.agent_configs.items():
            if agent_name in self.agent_processes:
                process_info = self.agent_processes[agent_name]
                process = process_info["process"]
                
                status[agent_name] = {
                    "running": process.poll() is None,
                    "pid": process.pid,
                    "port": config["port"],
                    "healthy": self.check_agent_health(agent_name, timeout=3)
                }
            else:
                status[agent_name] = {
                    "running": False,
                    "pid": None,
                    "port": config["port"],
                    "healthy": False
                }
        
        return status

# 全局Agent服务器管理器
agent_manager = AgentServerManager()

# 导入所有Agent的业务逻辑类
try:
    from AgentCore.Society.user_agent_a2a import AmazonServiceManager as UserServiceManager
    from AgentCore.Society.payment import AlipayOrderService
    # 导入正确的Amazon Agent (文件名有空格需要特殊处理)
    import importlib.util
    amazon_agent_path = os.path.join(os.path.dirname(__file__), "AgentCore", "Society", "a2a amazon agent.py")
    spec = importlib.util.spec_from_file_location("amazon_agent", amazon_agent_path)
    amazon_agent_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(amazon_agent_module)
    AmazonShoppingServiceManager = amazon_agent_module.AmazonShoppingServiceManager
    ThinkingMode = amazon_agent_module.ThinkingMode
    ALL_AGENTS_AVAILABLE = True
    print("✅ 所有Agent模块导入成功")
except ImportError as e:
    print(f"⚠️ Agent导入失败: {e}")
    ALL_AGENTS_AVAILABLE = False
    UserServiceManager = None
    AlipayOrderService = None
    AmazonShoppingServiceManager = None
    ThinkingMode = None

try:
    from python_a2a import A2AClient
    A2A_CLIENT_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ A2A客户端导入失败: {e}")
    A2A_CLIENT_AVAILABLE = False

app = Flask(__name__)
CORS(app)

# 配置JSON以正确显示中文，避免Unicode转义
app.config['JSON_AS_ASCII'] = False

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class WorkflowState(Enum):
    """固定工作流状态枚举"""
    INITIAL = "initial"                           # 等待用户购买意图输入
    PRODUCT_SEARCH = "product_search"             # User Agent搜索商品中
    PRODUCT_SELECTION = "product_selection"       # 等待用户选择商品
    PAYMENT_CREATION = "payment_creation"         # Payment Agent创建订单中  
    PAYMENT_CONFIRMATION = "payment_confirmation" # 等待用户确认支付
    PAYMENT_VERIFICATION = "payment_verification" # Payment Agent验证支付状态
    ADDRESS_COLLECTION = "address_collection"     # Amazon Agent收集地址信息
    ORDER_PROCESSING = "order_processing"         # Amazon Agent处理最终订单
    WORKFLOW_COMPLETE = "workflow_complete"       # 工作流完成

class FixedWorkflowOrchestrator:
    """固定工作流编排器 - 纯A2A协议版本，仅做Agent协调，所有回复由真实AI Agent生成"""
    
    def __init__(self):
        # 只保留A2A Agent配置，移除所有本地Agent实例
        self.a2a_agents = {
            "user_agent": {"url": "http://localhost:5011", "name": "User Agent"},
            "payment_agent": {"url": "http://localhost:5005", "name": "Payment Agent"},
            "amazon_agent": {"url": "http://localhost:5012", "name": "Amazon Agent"}
        }
        
        # 检查A2A服务可用性
        self._check_a2a_services()
    
    def _check_a2a_services(self):
        """检查A2A服务是否可用"""
        if not A2A_CLIENT_AVAILABLE:
            logger.warning("⚠️ A2A客户端不可用")
            return
            
        def check_service(agent_type: str, config: dict):
            try:
                client = A2AClient(config["url"])
                response = client.ask("health check")
                if response:
                    config["available"] = True
                    logger.info(f"✅ {config['name']} A2A服务可用: {config['url']}")
                else:
                    config["available"] = False
                    logger.warning(f"⚠️ {config['name']} A2A服务无响应: {config['url']}")
            except Exception as e:
                config["available"] = False
                logger.warning(f"⚠️ {config['name']} A2A服务不可用: {e}")
        
        # 并发检查所有A2A服务
        threads = []
        for agent_type, config in self.a2a_agents.items():
            thread = threading.Thread(target=check_service, args=(agent_type, config))
            thread.daemon = True
            thread.start()
            threads.append(thread)
        
        # 等待检查完成
        for thread in threads:
            thread.join(timeout=5)
    
    def _call_agent_pure_a2a(self, agent_type: str, message: str, context: Dict[str, Any] = None) -> str:
        """纯A2A调用，无降级逻辑，所有回复由真实AI Agent生成"""
        try:
            agent_config = self.a2a_agents.get(agent_type)
            if not agent_config:
                error_msg = f"未知的Agent类型: {agent_type}"
                logger.error(error_msg)
                return f"错误: {error_msg}"
            
            if not agent_config.get("available", False):
                error_msg = f"{agent_config['name']}服务不可用，请检查服务器状态"
                logger.error(error_msg)
                return f"错误: {error_msg}"
            
            # 构建包含上下文的完整消息
            if context:
                full_message = f"""工作流上下文：
当前状态: {context.get('workflow_state', 'unknown')}
历史记录: {context.get('conversation_history', [])}
会话数据: {context.get('session_data', {})}

用户消息: {message}"""
            else:
                full_message = message
            
            # 纯A2A调用
            client = A2AClient(agent_config["url"])
            response = client.ask(full_message)
            
            if response:
                logger.info(f"✅ {agent_config['name']} A2A调用成功")
                return response
            else:
                error_msg = f"{agent_config['name']}返回空响应"
                logger.error(error_msg)
                return f"错误: {error_msg}"
                
        except Exception as e:
            error_msg = f"调用{agent_type}失败: {str(e)}"
            logger.error(error_msg)
            return f"错误: {error_msg}"
    
    def _analyze_agent_response_for_state_transition(self, response: str, current_state: str) -> str:
        """分析Agent回复，判断是否需要状态转换（简单的关键词匹配）"""
        response_lower = response.lower()
        
        if current_state == WorkflowState.INITIAL.value:
            # 检测购买意图
            if any(keyword in response_lower for keyword in ["商品", "产品", "搜索", "找到", "购买", "product", "search"]):
                return WorkflowState.PRODUCT_SELECTION.value
                
        elif current_state == WorkflowState.PRODUCT_SELECTION.value:
            # 检测支付订单创建
            if any(keyword in response_lower for keyword in ["支付", "订单", "创建", "payment", "order", "alipay"]):
                return WorkflowState.PAYMENT_CONFIRMATION.value
                
        elif current_state == WorkflowState.PAYMENT_CONFIRMATION.value:
            # 检测支付验证
            if any(keyword in response_lower for keyword in ["验证", "查询", "状态", "verify", "status", "completed"]):
                return WorkflowState.ADDRESS_COLLECTION.value
                
        elif current_state == WorkflowState.ADDRESS_COLLECTION.value:
            # 检测订单处理
            if any(keyword in response_lower for keyword in ["地址", "收货", "amazon", "订单处理", "address"]):
                return WorkflowState.ORDER_PROCESSING.value
                
        elif current_state == WorkflowState.ORDER_PROCESSING.value:
            # 检测完成
            if any(keyword in response_lower for keyword in ["完成", "成功", "confirm", "complete", "success"]):
                return WorkflowState.WORKFLOW_COMPLETE.value
        
        # 默认保持当前状态
        return current_state
    
    def initialize_session_state(self, session_state: Dict[str, Any]):
        """初始化会话状态"""
        if 'workflow_state' not in session_state:
            session_state.update({
                'workflow_state': WorkflowState.INITIAL.value,
                'conversation_history': [],
                'session_data': {}
            })
    
    def handle_initial_state(self, user_input: str, session_state: Dict[str, Any], user_id: str, session_id: str) -> Dict[str, Any]:
        """处理初始状态 - 直接调用User Agent，让其自主判断和回复"""
        logger.info("🔄 初始状态 - 调用User Agent处理用户输入")
        
        # 构建上下文
        context = {
            'workflow_state': session_state['workflow_state'],
            'conversation_history': session_state.get('conversation_history', []),
            'session_data': session_state.get('session_data', {}),
            'user_id': user_id,
            'session_id': session_id
        }
        
        # 调用User Agent，让其自主处理
        response = self._call_agent_pure_a2a("user_agent", user_input, context)
        
        # 根据回复判断状态转换
        new_state = self._analyze_agent_response_for_state_transition(response, session_state['workflow_state'])
        session_state['workflow_state'] = new_state
        
        return {
            "success": True,
            "response": response,
            "workflow_state": new_state,
            "agent_called": "user_agent"
        }
    
    def handle_product_selection(self, user_input: str, session_state: Dict[str, Any], user_id: str, session_id: str) -> Dict[str, Any]:
        """处理商品选择状态 - 让Agent自主决定是调用Payment Agent还是继续商品相关对话"""
        logger.info("🔄 商品选择状态 - 调用User Agent分析用户意图")
        
        # 构建包含工作流状态的上下文消息
        context_message = f"""用户在商品选择阶段的输入: {user_input}

工作流状态: 用户正在选择商品，可能需要：
1. 如果用户确认购买某个商品，请调用Payment Agent创建支付订单
2. 如果用户还在浏览或询问商品信息，继续提供商品相关服务

历史对话: {session_state.get('conversation_history', [])}"""
        
        # 先调用User Agent分析意图
        context = {
            'workflow_state': session_state['workflow_state'],
            'conversation_history': session_state.get('conversation_history', []),
            'session_data': session_state.get('session_data', {})
        }
        
        user_response = self._call_agent_pure_a2a("user_agent", context_message, context)
        
        # 检查是否需要调用Payment Agent
        if any(keyword in user_response.lower() for keyword in ["确认购买", "支付", "订单", "payment"]):
            logger.info("🔄 检测到购买确认，调用Payment Agent")
            
            # 准备给Payment Agent的消息
            payment_message = f"""用户确认购买决定: {user_input}

User Agent分析结果: {user_response}

请为用户创建支付宝支付订单。"""
            
            payment_response = self._call_agent_pure_a2a("payment_agent", payment_message, context)
            
            # 合并两个Agent的回复
            combined_response = f"{user_response}\n\n{payment_response}"
            new_state = WorkflowState.PAYMENT_CONFIRMATION.value
            
            return {
                "success": True,
                "response": combined_response,
                "workflow_state": new_state,
                "agents_called": ["user_agent", "payment_agent"]
            }
        else:
            # 用户还在浏览，继续当前状态
            return {
                "success": True,
                "response": user_response,
                "workflow_state": session_state['workflow_state'],
                "agent_called": "user_agent"
            }
    
    def handle_payment_confirmation(self, user_input: str, session_state: Dict[str, Any], user_id: str, session_id: str) -> Dict[str, Any]:
        """处理支付确认状态 - 让Payment Agent自主处理"""
        logger.info("🔄 支付确认状态 - 调用Payment Agent处理")
        
        context = {
            'workflow_state': session_state['workflow_state'],
            'conversation_history': session_state.get('conversation_history', []),
            'session_data': session_state.get('session_data', {})
        }
        
        payment_message = f"""用户在支付确认阶段的输入: {user_input}

工作流状态: 用户正在确认支付，可能需要：
1. 如果用户确认支付，请查询支付状态
2. 如果支付成功，请为后续步骤做准备
3. 如果用户有支付相关问题，请解答

请根据用户输入自主处理。"""
        
        response = self._call_agent_pure_a2a("payment_agent", payment_message, context)
        
        # 检查是否支付成功，需要转到地址收集
        if any(keyword in response.lower() for keyword in ["成功", "完成", "success", "completed"]):
            logger.info("🔄 检测到支付成功，准备调用Amazon Agent收集地址")
            
            # 调用Amazon Agent开始地址收集
            amazon_message = f"""支付已完成，请开始收集用户地址信息：

支付结果: {response}
用户输入: {user_input}

请向用户收集完整的收货地址信息以便处理Amazon订单。"""
            
            amazon_response = self._call_agent_pure_a2a("amazon_agent", amazon_message, context)
            
            combined_response = f"{response}\n\n{amazon_response}"
            new_state = WorkflowState.ADDRESS_COLLECTION.value
            
            return {
                "success": True,
                "response": combined_response,
                "workflow_state": new_state,
                "agents_called": ["payment_agent", "amazon_agent"]
            }
        else:
            return {
                "success": True,
                "response": response,
                "workflow_state": session_state['workflow_state'],
                "agent_called": "payment_agent"
            }
    
    def handle_address_collection(self, user_input: str, session_state: Dict[str, Any], user_id: str, session_id: str) -> Dict[str, Any]:
        """处理地址收集状态 - 让Amazon Agent自主处理"""
        logger.info("🔄 地址收集状态 - 调用Amazon Agent处理")
        
        context = {
            'workflow_state': session_state['workflow_state'],
            'conversation_history': session_state.get('conversation_history', []),
            'session_data': session_state.get('session_data', {})
        }
        
        amazon_message = f"""用户提供的地址信息: {user_input}

工作流状态: 用户正在提供地址信息，请：
1. 验证地址信息是否完整
2. 如果完整，开始处理Amazon订单
3. 如果不完整，继续收集必要信息

请根据情况自主处理。"""
        
        response = self._call_agent_pure_a2a("amazon_agent", amazon_message, context)
        
        # 检查是否可以进入订单处理
        new_state = self._analyze_agent_response_for_state_transition(response, session_state['workflow_state'])
        session_state['workflow_state'] = new_state
        
        return {
            "success": True,
            "response": response,
            "workflow_state": new_state,
            "agent_called": "amazon_agent"
        }
    
    def handle_order_processing(self, user_input: str, session_state: Dict[str, Any], user_id: str, session_id: str) -> Dict[str, Any]:
        """处理订单处理状态 - 让Amazon Agent自主完成最终订单"""
        logger.info("🔄 订单处理状态 - 调用Amazon Agent完成订单")
        
        context = {
            'workflow_state': session_state['workflow_state'],
            'conversation_history': session_state.get('conversation_history', []),
            'session_data': session_state.get('session_data', {})
        }
        
        amazon_message = f"""请完成最终的Amazon订单处理:

用户输入: {user_input}
工作流状态: 准备完成订单

请使用MCP工具完成Amazon订单的最终处理并返回订单确认信息。"""
        
        response = self._call_agent_pure_a2a("amazon_agent", amazon_message, context)
        
        # 检查是否完成
        new_state = self._analyze_agent_response_for_state_transition(response, session_state['workflow_state'])
        session_state['workflow_state'] = new_state
        
        return {
            "success": True,
            "response": response,
            "workflow_state": new_state,
            "agent_called": "amazon_agent"
        }
    
    def handle_workflow_complete(self, user_input: str, session_state: Dict[str, Any], user_id: str, session_id: str) -> Dict[str, Any]:
        """处理工作流完成状态 - 让User Agent自主处理后续对话"""
        logger.info("🔄 工作流完成状态 - 调用User Agent处理")
        
        context = {
            'workflow_state': session_state['workflow_state'],
            'conversation_history': session_state.get('conversation_history', []),
            'session_data': session_state.get('session_data', {})
        }
        
        # 检查是否要开始新的购物流程
        if any(keyword in user_input.lower() for keyword in ["新", "重新", "再次", "开始", "new", "restart"]):
            # 重置工作流状态
            session_state['workflow_state'] = WorkflowState.INITIAL.value
            session_state['session_data'] = {}
            
            message = f"""用户要求开始新的购物流程: {user_input}

之前的购物已完成，现在开始新的购物流程。请为用户提供购物服务。"""
        else:
            message = f"""工作流已完成，用户输入: {user_input}

可以提供订单查询、购物建议或其他服务。"""
        
        response = self._call_agent_pure_a2a("user_agent", message, context)
        
        return {
            "success": True,
            "response": response,
            "workflow_state": session_state['workflow_state'],
            "agent_called": "user_agent"
        }
    
    def process_workflow(self, user_input: str, user_id: str = "default_user", session_id: str = None) -> Dict[str, Any]:
        """处理工作流的主入口 - 纯协调逻辑，所有回复由AI Agent生成"""
        try:
            # 创建或获取会话状态
            session_key = f"{user_id}:{session_id}" if session_id else f"{user_id}:default"
            
            if not hasattr(self, 'session_states'):
                self.session_states = {}
            
            if session_key not in self.session_states:
                self.session_states[session_key] = {}
                
            session_state = self.session_states[session_key]
            self.initialize_session_state(session_state)
            
            # 记录对话历史
            session_state['conversation_history'].append({
                'timestamp': datetime.now().isoformat(),
                'user_input': user_input,
                'workflow_state_before': session_state['workflow_state']
            })
            
            # 根据当前工作流状态分发处理（纯协调逻辑）
            current_state = WorkflowState(session_state['workflow_state'])
            
            if current_state == WorkflowState.INITIAL:
                result = self.handle_initial_state(user_input, session_state, user_id, session_id)
            elif current_state == WorkflowState.PRODUCT_SELECTION:
                result = self.handle_product_selection(user_input, session_state, user_id, session_id)
            elif current_state == WorkflowState.PAYMENT_CONFIRMATION:
                result = self.handle_payment_confirmation(user_input, session_state, user_id, session_id)
            elif current_state == WorkflowState.ADDRESS_COLLECTION:
                result = self.handle_address_collection(user_input, session_state, user_id, session_id)
            elif current_state == WorkflowState.ORDER_PROCESSING:
                result = self.handle_order_processing(user_input, session_state, user_id, session_id)
            elif current_state == WorkflowState.WORKFLOW_COMPLETE:
                result = self.handle_workflow_complete(user_input, session_state, user_id, session_id)
            else:
                # 未知状态，重置到初始状态
                session_state['workflow_state'] = WorkflowState.INITIAL.value
                result = self.handle_initial_state(user_input, session_state, user_id, session_id)
            
            # 更新对话历史记录
            session_state['conversation_history'][-1].update({
                'response': result.get('response', ''),
                'workflow_state_after': result.get('workflow_state', ''),
                'agents_called': result.get('agents_called', result.get('agent_called', []))
            })
            
            # 添加系统信息到返回结果
            result.update({
                'timestamp': datetime.now().isoformat(),
                'session_id': session_id,
                'user_id': user_id,
                'conversation_turn': len(session_state['conversation_history']),
                'pure_a2a_mode': True
            })
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 工作流处理失败: {e}")
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "response": f"工作流协调器遇到错误：{str(e)}",
                "workflow_state": WorkflowState.INITIAL.value,
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "pure_a2a_mode": True
            }

# 全局固定工作流编排器实例
workflow_orchestrator = FixedWorkflowOrchestrator()

@app.route('/')
def index():
    """主页"""
    return jsonify({
        'status': 'ok',
        'message': '固定工作流购物助手 - 纯A2A多Agent协作系统',
        'version': '5.0-pure-a2a',
        'system_type': 'Fixed Workflow Multi-Agent System (Pure A2A)',
        'architecture': 'Pure A2A Protocol - No Local Fallback',
        'workflow_states': [state.value for state in WorkflowState],
        'features': [
            '固定购物工作流程（纯协调逻辑）',
            'User Agent: 意图理解、商品搜索（真实AI回复）',
            'Payment Agent: 支付宝订单创建和验证（真实AI回复）',
            'Amazon Agent: 地址收集和一键支付（真实AI回复）',
            '纯A2A协议通信（无本地降级）',
            '真实AI Agent响应（无预设回复）',
            'Agent间协作通信',
            '状态驱动的用户体验'
        ],
        'workflow_flow': [
            '1. 用户输入购买意图 → User Agent自主分析和搜索',
            '2. 用户选择商品 → User Agent判断意图 → Payment Agent创建订单',
            '3. 用户确认支付 → Payment Agent自主验证支付状态',
            '4. 支付成功 → Amazon Agent自主收集地址信息',
            '5. Amazon Agent自主执行一键支付完成订单'
        ],
        'agent_communication': [
            'User Agent ↔ Payment Agent: 购买确认和订单创建',
            'Payment Agent ↔ Amazon Agent: 支付完成和地址收集',
            'User Agent ↔ Amazon Agent: 订单确认和状态查询'
        ],
        'endpoints': {
            'chat': '/api/chat',
            'health': '/api/health',
            'status': '/api/status',
            'agents_start': '/api/agents/start',
            'agents_stop': '/api/agents/stop',
            'agents_status': '/api/agents/status'
        }
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """处理聊天请求 - 固定工作流版本"""
    try:
        # 验证请求格式
        data = request.get_json()
        if not data or 'message' not in data:
            logger.warning("❌ 请求格式错误，缺少message字段")
            return jsonify({
                'success': False,
                'error': '请求格式错误，缺少message字段',
                'error_type': 'invalid_request'
            }), 400

        user_message = data['message'].strip()
        if not user_message:
            logger.warning("❌ 消息内容为空")
            return jsonify({
                'success': False,
                'error': '消息内容不能为空',
                'error_type': 'empty_message'
            }), 400

        # 获取用户ID和会话ID
        user_id = data.get('user_id', 'default_user')
        session_id = data.get('session_id', None)

        logger.info(f"🔍 [{datetime.now().strftime('%H:%M:%S')}] 固定工作流处理请求")
        logger.info(f"📝 用户: {user_id}, 会话: {session_id}, 消息: {user_message}")

        # 使用固定工作流编排器处理请求
        result = workflow_orchestrator.process_workflow(user_message, user_id, session_id)
        
        if result["success"]:
            logger.info(f"✅ [{datetime.now().strftime('%H:%M:%S')}] 工作流处理成功 - 状态: {result.get('workflow_state')}")
        else:
            logger.warning(f"⚠️ [{datetime.now().strftime('%H:%M:%S')}] 工作流处理失败")

        return jsonify(result)

    except Exception as e:
        logger.error(f"❌ [{datetime.now().strftime('%H:%M:%S')}] API错误: {e}")
        logger.error(f"🔍 详细错误信息: {traceback.format_exc()}")
        
        return jsonify({
            'success': False,
            'error': '固定工作流系统暂时不可用，请稍后重试',
            'error_type': 'server_error',
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查 - 检查所有A2A Agent服务状态"""
    try:
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'system_type': 'Fixed Workflow Multi-Agent (Pure A2A)',
            'agents': {},
            'workflow_system': 'operational'
        }
        
        # 检查各个A2A Agent的健康状态
        for agent_type, agent_config in workflow_orchestrator.a2a_agents.items():
            try:
                health_status['agents'][agent_type] = {
                    'status': 'available' if agent_config.get("available", False) else 'unavailable',
                    'url': agent_config["url"],
                    'name': agent_config["name"],
                    'a2a_available': agent_config.get("available", False)
                }
            except Exception as e:
                health_status['agents'][agent_type] = {
                    'status': 'error', 
                    'error': str(e),
                    'url': agent_config.get("url", "unknown"),
                    'name': agent_config.get("name", agent_type)
                }
        
        # 判断整体健康状态
        agent_statuses = [agent['status'] for agent in health_status['agents'].values()]
        if 'available' not in agent_statuses:
            health_status['status'] = 'unhealthy'
            return jsonify(health_status), 503
        elif 'error' in agent_statuses or 'unavailable' in agent_statuses:
            health_status['status'] = 'degraded'
        
        return jsonify(health_status)
        
    except Exception as e:
        logger.error(f"❌ 健康检查失败: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    """获取详细的服务状态"""
    try:
        status = {
            'timestamp': datetime.now().isoformat(),
            'system_type': 'Fixed Workflow Multi-Agent Orchestrator (Pure A2A)',
            'version': '5.0-pure-a2a',
            'mode': 'Pure A2A (No Local Fallback)',
            'a2a_agents': workflow_orchestrator.a2a_agents,
            'workflow_states': [state.value for state in WorkflowState],
            'active_sessions': len(getattr(workflow_orchestrator, 'session_states', {})),
            'capabilities': {
                'fixed_workflow': True,
                'pure_a2a_communication': True,
                'real_ai_responses': True,
                'no_preset_replies': True,
                'agent_coordination': True,
                'state_management': True,
                'multi_session_support': True
            },
            'agent_servers': agent_manager.get_agent_status()
        }
        
        return jsonify({
            'success': True,
            'status': status
        })
        
    except Exception as e:
        logger.error(f"❌ 获取状态失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 新增Agent服务器管理API
@app.route('/api/agents/start', methods=['POST'])
def start_agents():
    """启动所有Agent服务器"""
    try:
        results = agent_manager.start_all_agents()
        ready_status = agent_manager.wait_for_agents_ready()
        
        return jsonify({
            'success': True,
            'start_results': results,
            'ready_status': ready_status,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"❌ 启动Agent服务器失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/agents/stop', methods=['POST'])
def stop_agents():
    """停止所有Agent服务器"""
    try:
        agent_manager.shutdown_all_agents()
        
        return jsonify({
            'success': True,
            'message': '所有Agent服务器已停止',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"❌ 停止Agent服务器失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/agents/status', methods=['GET'])
def get_agents_status():
    """获取Agent服务器状态"""
    try:
        status = agent_manager.get_agent_status()
        
        return jsonify({
            'success': True,
            'agents': status,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"❌ 获取Agent状态失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 【修改】新增：用户登录接口
@app.route('/api/auth/login', methods=['POST'])
def user_login():
    """用户登录 - 只接收邮箱和密码数据"""
    try:
        data = request.get_json()
        email_or_phone = data.get('email_or_phone', '')
        password = data.get('password', '')
        
        logger.info(f"🔐 收到登录数据 - 账号: {email_or_phone}, 密码: {password}")
        
        # 只返回成功，不做任何验证
        return jsonify({
            'success': True,
            'message': '已收到登录数据',
            'data': {
                'email_or_phone': email_or_phone,
                'received_at': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"❌ 接收登录数据失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 【修改】新增：用户注册接口
@app.route('/api/auth/signup', methods=['POST'])
def user_signup():
    """用户注册 - 接收用户名、邮箱、手机号、验证码"""
    try:
        data = request.get_json()
        username = data.get('username', '')
        email = data.get('email', '')
        phone_number = data.get('phone_number', '')
        password = data.get('password', '')
        
        logger.info(f"✍️ 收到注册数据 - 用户名: {username}, 邮箱: {email}, 手机: {phone_number}, 密码: {password}")
        
        # 只返回成功，不做任何验证
        return jsonify({
            'success': True,
            'message': '已收到注册数据',
            'data': {
                'username': username,
                'email': email,
                'phone_number': phone_number,
                'received_at': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"❌ 接收注册数据失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 【修改】新增：获取验证码接口
@app.route('/api/auth/verification-code', methods=['POST'])
def get_verification_code():
    """获取验证码 - 接收用户需要验证码的请求"""
    try:
        data = request.get_json()
        phone_number = data.get('phone_number', '')
        
        logger.info(f"📱 用户请求验证码 - 手机号: {phone_number}")
        
        # 只返回成功，不真的发送短信
        return jsonify({
            'success': True,
            'message': '验证码请求已收到',
            'data': {
                'phone_number': phone_number,
                'requested_at': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"❌ 获取验证码失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# 【修改】新增接口 - 获取聊天历史记录
@app.route('/api/chat/history', methods=['GET'])
def get_chat_history():
    """获取用户的聊天历史记录"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        session_id = request.args.get('session_id')
        
        logger.info(f"📜 获取聊天历史 - 用户: {user_id}, 会话: {session_id}")
        
        # 从工作流编排器获取会话历史
        session_key = f"{user_id}:{session_id}" if session_id else f"{user_id}:default"
        
        if hasattr(workflow_orchestrator, 'session_states') and session_key in workflow_orchestrator.session_states:
            session_state = workflow_orchestrator.session_states[session_key]
            conversation_history = session_state.get('conversation_history', [])
            
            # 转换为前端需要的消息格式
            messages = []
            for entry in conversation_history:
                # 添加用户消息
                if 'user_input' in entry:
                    messages.append({
                        'role': 'user',
                        'content': entry['user_input'],
                        'timestamp': entry.get('timestamp', '')
                    })
                # 添加助手回复
                if 'response' in entry:
                    messages.append({
                        'role': 'assistant',
                        'content': entry['response'],
                        'timestamp': entry.get('timestamp', '')
                    })
            
            return jsonify({
                'success': True,
                'messages': messages,
                'session_id': session_id,
                'total_count': len(messages),
                'timestamp': datetime.now().isoformat()
            })
        else:
            # 会话不存在或无历史记录
            return jsonify({
                'success': True,
                'messages': [],
                'session_id': session_id,
                'total_count': 0,
                'message': '暂无历史记录',
                'timestamp': datetime.now().isoformat()
            })
            
    except Exception as e:
        logger.error(f"❌ 获取聊天历史失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 【修改】新增接口 - 创建新会话
@app.route('/api/chat/new_session', methods=['POST'])
def create_new_session():
    """创建新的聊天会话"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'default_user')
        
        # 生成新的会话ID
        import uuid
        new_session_id = str(uuid.uuid4())
        
        logger.info(f"🆕 创建新会话 - 用户: {user_id}, 会话ID: {new_session_id}")
        
        # 初始化新会话的状态（在工作流编排器中）
        session_key = f"{user_id}:{new_session_id}"
        if not hasattr(workflow_orchestrator, 'session_states'):
            workflow_orchestrator.session_states = {}
        
        workflow_orchestrator.session_states[session_key] = {
            'workflow_state': WorkflowState.INITIAL.value,
            'conversation_history': [],
            'session_data': {},
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'session_id': new_session_id,
            'user_id': user_id,
            'message': '新会话已创建',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ 创建新会话失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 【修改】新增接口 - 创建订单
@app.route('/api/orders/create', methods=['POST'])
def create_order():
    """创建购物订单"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['user_id', 'product_name', 'price', 'total_amount']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'缺少必需字段: {field}',
                    'timestamp': datetime.now().isoformat()
                }), 400
        
        # 生成订单ID
        import uuid
        order_id = f"ORDER_{datetime.now().strftime('%Y%m%d%H%M%S')}_{str(uuid.uuid4())[:8]}"
        
        # 获取砍价状态
        is_bargain = data.get('is_bargain', False)
        
        # 构建订单数据
        order = {
            'order_id': order_id,
            'user_id': data['user_id'],
            'product_id': data.get('product_id', ''),
            'product_name': data['product_name'],
            'quantity': data.get('quantity', 1),
            'price': data['price'],  # 商品单价
            'total_amount': data['total_amount'],  # 总价
            'is_bargain': is_bargain,  # 记录是否砍价订单
            'shipping_address': data.get('shipping_address', ''),
            'contact': data.get('contact', ''),
            'status': 'pending',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        # 【修改】日志中显示砍价信息
        bargain_tag = "[砍价订单]" if is_bargain else "[正常订单]"
        logger.info(f"📦 创建订单成功 {bargain_tag} - 订单ID: {order_id}, 用户: {data['user_id']}, 商品: {data['product_name']}, 单价: ${data['price']}, 总价: ${data['total_amount']}")
        
        # 【修改】在返回消息中包含砍价信息
        success_message = f"订单创建成功{'（已享受砍价优惠）' if is_bargain else ''}"
        
        return jsonify({
            'success': True,
            'order': order,
            'message': success_message,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ 创建订单失败: {e}")
        logger.error(f"🔍 详细错误: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 【修改】新增接口 - 确认支付
@app.route('/api/payment/confirm', methods=['POST'])
def confirm_payment():
    """确认支付订单"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        if 'order_id' not in data or 'amount' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段（order_id 或 amount）',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        # 生成支付ID
        import uuid
        payment_id = f"PAY_{datetime.now().strftime('%Y%m%d%H%M%S')}_{str(uuid.uuid4())[:8]}"
        
        # 构建支付数据
        payment = {
            'payment_id': payment_id,
            'order_id': data['order_id'],
            'payment_method': data.get('payment_method', 'alipay'),
            'amount': data['amount'],  # 使用前端传来的金额（可能是砍价后的）
            'status': 'pending',  # pending, success, failed
            'payment_url': f'https://payment.example.com/pay/{payment_id}',  # 模拟支付链接
            'qr_code_url': f'https://payment.example.com/qr/{payment_id}',  # 模拟二维码链接
            'created_at': datetime.now().isoformat(),
            'expires_at': (datetime.now().timestamp() + 1800)  # 30分钟后过期
        }
        
        logger.info(f"💳 支付已发起 - 支付ID: {payment_id}, 订单ID: {data['order_id']}, 支付金额: ${data['amount']}, 支付方式: {data.get('payment_method', 'alipay')}")
        
        return jsonify({
            'success': True,
            'payment': payment,
            'message': '支付已发起，请完成支付',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ 支付确认失败: {e}")
        logger.error(f"🔍 详细错误: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 【新增接口】砍价算法接口
@app.route('/api/bargain', methods=['POST'])
def bargain_price():
    """处理砍价请求，使用砍价算法计算优惠后的价格"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        if 'original_price' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段: original_price',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        original_price = float(data['original_price'])
        product_name = data.get('product_name', 'Christmas Tree')
        product_id = data.get('product_id', 'product_123')
        user_id = data.get('user_id', 'default_user')
        
        logger.info(f"💰 收到砍价请求 - 用户: {user_id}, 商品: {product_name}, 原价: ${original_price}")
        
        # 创建用户Agent和谈判对象
        user_agent = UserAgentNegotiation(user_id)
        
        # 设置用户因素（可以根据实际用户数据调整）
        user_factors = UserFactors(
            user_cash_balance=5000.0,
            user_trip_urgency_level=0.8,
            user_current_purchase_intent_score=0.9,
            user_value_of_time_score=0.7,
            user_comfort_preference_score=0.6,
            service_quality_preference=0.7,
            user_promotion_response_speed=0.8,
            user_risk_aversion_score=0.5,
            user_available_credit_limit=3000.0,
            user_time_to_planned_trip_days=7,
            trip_postponable=True,
            trip_postponable_days=3
        )
        user_agent.user_factors = user_factors
        
        # 创建商家因素（模拟商家情况）
        merchant_factors = MerchantFactors(
            base_cost=original_price * 0.6,
            production_cost=original_price * 0.1,
            operational_cost=original_price * 0.05,
            minimum_profit_margin=0.10,  # 最低利润率10%
            target_profit_margin=0.25,   # 目标利润率25%
            current_inventory=100,
            inventory_turnover_rate=0.6,
            competitor_current_lowest_price=original_price * 0.85,  # 修正字段名
            seasonal_demand=0.9,  # 圣诞季高需求
            sales_target_completion_ratio=0.75,
            profit_target_completion_ratio=0.8
        )
        
        # 创建谈判游戏实例
        negotiation_game = NegotiationGame()
        
        # 发起谈判
        import uuid as uuid_module
        session_id = f"NEGO_{user_id}_{uuid_module.uuid4().hex[:8]}"
        session = negotiation_game.initiate_negotiation(
            session_id=session_id,
            product_id=product_id,
            product_name=product_name,
            base_price=original_price,
            user_factors=user_factors,
            merchant_factors=merchant_factors
        )
        
        # 计算砍价后的价格（使用用户愿意支付价格和商家可接受价格的中间值）
        user_willingness_price = session.initial_user_price
        merchant_acceptable_price = session.initial_merchant_price
        
        # 砍价后的价格：取用户意愿价格和商家可接受价格的平均值
        # 确保不低于商家底价，不高于原价
        bargained_price = (user_willingness_price + merchant_acceptable_price) / 2
        bargained_price = max(merchant_acceptable_price, min(bargained_price, original_price * 0.95))
        
        # 计算折扣百分比
        discount_percentage = ((original_price - bargained_price) / original_price) * 100
        
        # 计算总价（含服务费）
        service_fee = 0.8
        total_price = round(bargained_price + service_fee, 2)
        bargained_price = round(bargained_price, 2)
        
        logger.info(
            f"✅ 砍价成功 - 原价: ${original_price}, 砍价后: ${bargained_price}, "
            f"折扣: {discount_percentage:.1f}%, 总价: ${total_price}"
        )
        
        return jsonify({
            'success': True,
            'original_price': original_price,
            'bargained_price': bargained_price,
            'total_price': total_price,
            'discount_percentage': round(discount_percentage, 1),
            'savings': round(original_price - bargained_price, 2),
            'service_fee': service_fee,
            'session_id': session_id,
            'message': f'恭喜！砍价成功，为您节省了 ${original_price - bargained_price:.2f}',
            'negotiation_details': {
                'user_willingness_price': round(user_willingness_price, 2),
                'merchant_acceptable_price': round(merchant_acceptable_price, 2),
                'discount_reason': '基于您的购买意愿、商家库存情况和市场竞争综合计算'
            },
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ 砍价处理失败: {e}")
        logger.error(f"🔍 详细错误: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 【修改】新增接口 - 获取订单详情
@app.route('/api/orders/<order_id>', methods=['GET'])
def get_order_details(order_id):
    """获取订单详细信息和物流追踪"""
    try:
        logger.info(f"🔍 查询订单详情 - 订单ID: {order_id}")
        
        # 模拟订单详情数据（实际应该从数据库查询）
        order = {
            'order_id': order_id,
            'status': 'shipped',  # pending, confirmed, paid, shipped, delivered, completed
            'product': {
                'name': 'Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor',
                'price': 79.99,
                'quantity': 1,
                'image_url': '/1767011307409.jpg'
            },
            'total_amount': 80.8,
            'shipping_address': 'Room 104, Anju Garden',
            'contact': '15602901221',
            'tracking': {
                'current_status': 'in_transit',
                'seller': {
                    'name': 'Holiday Essence',
                    'status': 'shipped',
                    'timestamp': '2025-12-20T10:00:00Z'
                },
                'payment_agent': {
                    'name': 'Alipay',
                    'status': 'completed',
                    'timestamp': '2025-12-20T09:30:00Z'
                },
                'logistics': {
                    'name': 'Shunfeng Express',
                    'status': 'in_transit',
                    'estimated_delivery': '2025-12-23T15:00:00Z'
                },
                'arbitration_agents': [
                    {'name': 'Shenzhen Notary', 'available': True},
                    {'name': 'E-commerce DAO', 'available': True}
                ]
            },
            'created_at': '2025-12-20T09:00:00Z',
            'updated_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'order': order,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ 获取订单详情失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 错误处理
@app.errorhandler(404)
def not_found(error):
    # 【修改】更新可用端点列表，添加新增的接口
    return jsonify({
        'success': False,
        'error': '请求的资源不存在',
        'available_endpoints': [
            '/api/chat',
            '/api/chat/history',
            '/api/chat/new_session',
            '/api/health',
            '/api/status',
            '/api/agents/start',
            '/api/agents/stop',
            '/api/agents/status',
            '/api/orders/create',
            '/api/orders/<order_id>',
            '/api/payment/confirm'
        ]
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': '服务器内部错误，请稍后重试',
        'timestamp': datetime.now().isoformat()
    }), 500

def startup_sequence():
    """启动序列 - 自动启动Agent服务器"""
    print("\n" + "="*80)
    print("🚀 固定工作流购物助手服务启动序列 (纯A2A架构)")
    print("="*80)
    
    # 1. 启动所有Agent服务器
    print("🤖 第一步：启动所有Agent服务器...")
    start_results = agent_manager.start_all_agents()
    
    # 显示启动结果
    for agent_name, success in start_results.items():
        status = "✅ 成功" if success else "❌ 失败"
        print(f"   {agent_name}: {status}")
    
    # 2. 等待所有服务器就绪
    print("\n⏳ 第二步：等待Agent服务器就绪...")
    ready_status = agent_manager.wait_for_agents_ready()
    
    # 显示就绪状态
    all_ready = all(ready_status.values())
    if all_ready:
        print("🎉 所有Agent服务器已就绪！")
    else:
        print("⚠️ 部分Agent服务器未就绪")
        for agent_name, ready in ready_status.items():
            status = "✅ 就绪" if ready else "❌ 未就绪"
            print(f"   {agent_name}: {status}")
    
    # 3. 更新工作流编排器的A2A配置
    print("\n🔄 第三步：更新A2A配置...")
    workflow_orchestrator._check_a2a_services()
    
    # 显示最终状态
    print("\n📊 系统状态总览:")
    print("🏗️ 架构特点:")
    print("   • 纯A2A协议通信 - 无本地降级")
    print("   • 真实AI Agent回复 - 无预设回复")
    print("   • 工作流纯协调逻辑 - 不包含业务逻辑")
    print("   • Agent间直接通信 - 支持协作")
    print()
    print("🔄 工作流程:")
    print("   1️⃣ 用户购买意图输入 → User Agent自主分析搜索")
    print("   2️⃣ 用户选择商品 → User Agent判断 → Payment Agent创建订单")
    print("   3️⃣ 用户确认支付 → Payment Agent自主验证支付状态")
    print("   4️⃣ 支付成功 → Amazon Agent自主收集地址信息")
    print("   5️⃣ Amazon Agent自主执行一键支付完成订单")
    print()
    print("🤖 Agent协作:")
    print("   • User Agent: 意图理解、商品搜索、购买决策")
    print("   • Payment Agent: 订单创建、支付验证、状态查询")
    print("   • Amazon Agent: 地址收集、一键支付、订单处理")
    print("   • 所有回复由真实AI自主生成")
    print()
    print("🔧 系统特性:")
    print("   • 自动启动Agent服务器")
    print("   • 固定工作流状态管理")
    print("   • 纯A2A协议架构")
    print("   • 真实AI Agent响应")
    print("   • Agent间协作通信")
    print("   • 多用户多会话支持")
    print()
    port = int(os.environ.get('FLASK_PORT', 8000))
    print(f"🌐 访问地址: http://localhost:{port}")
    print("📡 主要API:")
    print("   • POST /api/chat - 聊天接口（纯A2A模式）")
    print("   • GET /api/health - A2A服务健康检查")
    print("   • GET /api/status - 详细状态（含A2A状态）")
    print("   • POST /api/agents/start - 启动Agent服务器")
    print("   • POST /api/agents/stop - 停止Agent服务器")
    print()
    port = int(os.environ.get('FLASK_PORT', 8000))
    print("💡 使用示例:")
    print(f"   curl -X POST http://localhost:{port}/api/chat \\")
    print("        -H 'Content-Type: application/json' \\")
    print("        -d '{\"message\":\"我想买iPhone 15\",\"user_id\":\"user123\"}'")
    print()
    print("🎯 关键特点:")
    print("   • 所有回复由真实AI Agent生成")
    print("   • 工作流仅做状态管理和Agent调度")
    print("   • 支持Agent间直接通信协作")
    print("   • 无任何预设回复或本地降级")
    print("\n" + "="*80)
    
    return all_ready

if __name__ == '__main__':
    try:
        # 执行启动序列
        startup_success = startup_sequence()
        
        # 启动Flask应用
        logger.info("🚀 启动Flask Web服务器...")
        # 使用8000端口，避免与macOS AirPlay Receiver冲突（默认占用5000端口）
        port = int(os.environ.get('FLASK_PORT', 8000))
        app.run(
            host='0.0.0.0',
            port=port,
            debug=False,
            threaded=True  # 启用多线程支持异步调用和A2A通信
        )
        
    except KeyboardInterrupt:
        print("\n🛑 收到中断信号，正在关闭...")
        agent_manager.shutdown_all_agents()
        print("✅ 服务已安全关闭")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        logger.error(f"启动失败: {e}")
        agent_manager.shutdown_all_agents()
        sys.exit(1) 