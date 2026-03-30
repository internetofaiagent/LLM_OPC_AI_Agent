import { useState } from 'react'
import LoginPage from './pages/LoginPage'
import SignUpPage from './pages/SignUpPage'
import HomePage from './pages/HomePage'
import ChatPage from './pages/ChatPage'
import UserConfig from './pages/UserConfig'
import AgentsPage from './pages/AgentsPage'
import OpcPage from './pages/OpcPage'

function App() {
  const [currentPage, setCurrentPage] = useState<'login' | 'signup' | 'home' | 'chat' | 'userconfig' | 'agents' | 'opc'>('login')
  // 【新增】添加状态保存用户输入的消息，用于传递给 ChatPage 显示
  const [userMessage, setUserMessage] = useState('')
  // 【新增】添加状态控制 ChatPage 的初始视图
  const [chatInitialView, setChatInitialView] = useState<'chat' | 'orderTracking'>('chat')
  // 【新增】用于追踪是否应该显示Order页面的返回按钮
  const [showOrderBackButton, setShowOrderBackButton] = useState(false)
  // 【新增】用于追踪是否应该显示OPC页面的返回按钮
  const [showOpcBackButton, setShowOpcBackButton] = useState(false)
  // 【新增】用于保存进入OPC页面前的页面
  const [fromPageBeforeOpc, setFromPageBeforeOpc] = useState<'login' | 'signup' | 'home' | 'chat' | 'userconfig' | 'agents'>('home')

  const handleNavigateToSignUp = () => {
    setCurrentPage('signup')
  }

  const handleNavigateToLogin = () => {
    setCurrentPage('login')
  }

  const handleLoginSuccess = () => {
    setCurrentPage('home')
  }

  // 【修改】接收用户消息参数，保存到状态中
  const handleStartChat = (message: string) => {
    setUserMessage(message)  // 保存用户输入的消息
    setChatInitialView('chat')  // 设置为聊天视图
    setCurrentPage('chat')
  }

  // 【修改】导航到订单页面 - 从导航栏进入（不显示返回键）
  const handleNavigateToOrders = () => {
    setChatInitialView('orderTracking')
    setShowOrderBackButton(false)  // 从导航栏进入，不显示返回按钮
    setCurrentPage('chat')
  }

  // 【新增】从聊天内容进入订单页面（显示返回键）
  const handleNavigateToOrdersWithBack = () => {
    setChatInitialView('orderTracking')
    setShowOrderBackButton(true)  // 从聊天内容进入，显示返回按钮
  }

  // 【新增】从Order页面返回
  const handleBackFromOrder = () => {
    if (showOrderBackButton) {
      // 从聊天内容进入order的，返回到聊天视图
      setChatInitialView('chat')
      setShowOrderBackButton(false)
      // 保持在chat页面，不切换currentPage
    }
  }

  const handleBackToHome = () => {
    setCurrentPage('home')
  }

  const handleNavigateToUserConfig = () => {
    setCurrentPage('userconfig')
  }

  const handleNavigateToAgents = () => {
    setCurrentPage('agents')
  }

  // 【修改】导航到OPC页面 - 区分从导航栏和其他来源
  const handleNavigateToOpc = (fromNavBar: boolean = true) => {
    if (fromNavBar) {
      // 从导航栏进入，不显示返回按钮
      setShowOpcBackButton(false)
    } else {
      // 从其他页面进入，显示返回按钮
      setShowOpcBackButton(true)
      setFromPageBeforeOpc(currentPage as 'login' | 'signup' | 'home' | 'chat' | 'userconfig' | 'agents')
    }
    setCurrentPage('opc')
  }

  // 【新增】从OPC页面返回
  const handleBackFromOpc = () => {
    if (showOpcBackButton) {
      setCurrentPage(fromPageBeforeOpc)
      setShowOpcBackButton(false)
    }
  }

  return (
    <>
      {currentPage === 'login' && <LoginPage onSignUp={handleNavigateToSignUp} onLoginSuccess={handleLoginSuccess} />}
      {currentPage === 'signup' && <SignUpPage onBack={handleNavigateToLogin} />}
      {currentPage === 'home' && <HomePage onStartChat={handleStartChat} onNavigateToUserConfig={handleNavigateToUserConfig} onNavigateToAgents={handleNavigateToAgents} onNavigateToOpc={handleNavigateToOpc} onNavigateToOrders={handleNavigateToOrders} />}
      {/* 【修改】传递用户消息、初始视图、导航回调、Order返回按钮状态到 ChatPage */}
      {currentPage === 'chat' && <ChatPage onBack={handleBackToHome} userMessage={userMessage} initialView={chatInitialView} onHomeClick={handleBackToHome} onOPCClick={handleNavigateToOpc} onAgentsClick={handleNavigateToAgents} onNavigateToUserConfig={handleNavigateToUserConfig} showOrderBackButton={showOrderBackButton} onBackFromOrder={handleBackFromOrder} onNavigateToOrdersWithBack={handleNavigateToOrdersWithBack} />}
      {currentPage === 'userconfig' && <UserConfig onNavigateBack={handleBackToHome} onNavigateToAgents={handleNavigateToAgents} onNavigateToOrders={handleNavigateToOrders} onNavigateToOpc={handleNavigateToOpc} />}
      {currentPage === 'agents' && <AgentsPage onNavigateToHome={handleBackToHome} onNavigateToUserConfig={handleNavigateToUserConfig} onNavigateToOpc={handleNavigateToOpc} onNavigateToOrders={handleNavigateToOrders} onStartChat={handleStartChat} />}
      {currentPage === 'opc' && <OpcPage onNavigateToHome={handleBackToHome} onNavigateToAgents={handleNavigateToAgents} onNavigateToUserConfig={handleNavigateToUserConfig} onNavigateToOrders={handleNavigateToOrders} onStartChat={handleStartChat} showBackButton={showOpcBackButton} onBackFromOpc={handleBackFromOpc} />}
    </>
  )
}

export default App
