import { useState, useEffect } from 'react'
import './ChatPage.css'

interface ChatPageProps {
  onBack: () => void
  // 【新增】接收从 HomePage 传来的用户消息
  userMessage?: string
  // 【新增】初始显示的页面视图
  initialView?: 'chat' | 'orderTracking'
  // 【新增】导航回调函数
  onHomeClick?: () => void
  onOPCClick?: () => void
  onAgentsClick?: () => void
  onNavigateToUserConfig?: () => void
  // 【新增】是否显示Order页面的返回按钮
  showOrderBackButton?: boolean
  // 【新增】从Order页面返回的回调
  onBackFromOrder?: () => void
  // 【新增】从聊天内容进入Order页面的回调（显示返回键）
  onNavigateToOrdersWithBack?: () => void
}

const ChatPage = ({ onBack, userMessage, initialView = 'chat', onHomeClick, onOPCClick, onAgentsClick, onNavigateToUserConfig, showOrderBackButton = false, onBackFromOrder, onNavigateToOrdersWithBack }: ChatPageProps) => {
  const [inputValue, setInputValue] = useState('')
  const [showProductRecommendation, setShowProductRecommendation] = useState(false)
  const [showOrderConfirm, setShowOrderConfirm] = useState(false)
  const [showPaymentConfirm, setShowPaymentConfirm] = useState(false)
  const [showOrderSuccess, setShowOrderSuccess] = useState(false)
  const [showOrderTracking, setShowOrderTracking] = useState(initialView === 'orderTracking')
  const [showBargain, setShowBargain] = useState(false)
  const [showBargainMessage, setShowBargainMessage] = useState(false)
  
  // 【新增】当前显示的用户消息（用于底部输入框发送新消息后更新显示）
  const [currentUserMessage, setCurrentUserMessage] = useState(userMessage || '')

  // 【新增】商品价格状态
  const [itemPrice, setItemPrice] = useState(79.99)  // 商品单价
  const [totalPrice, setTotalPrice] = useState(80.8)  // 总价（含费用）
  const [bargainedItemPrice, setBargainedItemPrice] = useState(71.99)  // 砍价后的商品单价(默认，后面接入算法)
  const [bargainedTotalPrice, setBargainedTotalPrice] = useState(72.79)  // 砍价后的总价

  // 【修改】添加后端对接相关的状态管理
  const [isLoading, setIsLoading] = useState(false)  // 加载状态
  const [sessionId, setSessionId] = useState<string | null>(null)  // 会话ID
  const [messages, setMessages] = useState<Array<{role: string, content: string}>>([])  // 消息历史
  const [currentProduct, setCurrentProduct] = useState<any>(null)  // 当前选中的商品
  const [orderData, setOrderData] = useState<any>(null)  // 订单数据

  useEffect(() => {
    const timer = setTimeout(() => {
      setShowProductRecommendation(true)
    }, 5000)

    return () => clearTimeout(timer)
  }, [])

  // 【新增】当userMessage props更新时，同步到currentUserMessage
  useEffect(() => {
    if (userMessage) {
      setCurrentUserMessage(userMessage)
    }
  }, [userMessage])

  useEffect(() => {
    if (showPaymentConfirm) {
      const timer = setTimeout(() => {
        setShowOrderSuccess(true)
      }, 5000)

      return () => clearTimeout(timer)
    }
  }, [showPaymentConfirm])

  // 【新增】根据 initialView 设置初始显示页面
  useEffect(() => {
    if (initialView === 'orderTracking') {
      setShowOrderTracking(true)
      setShowProductRecommendation(false)
    } else {
      setShowOrderTracking(false)
    }
  }, [initialView])

  // 【修改】History按钮 - 获取聊天历史（需要后端新建 GET /api/chat/history 接口）
  const handleHistory = async () => {
    try {
      // ⚠️ 注意：此接口后端尚未实现，需要在 appProduction.py 中添加
      const response = await fetch(`/api/chat/history?user_id=default_user&session_id=${sessionId}`)
      const data = await response.json()
      
      if (data.success) {
        setMessages(data.messages)
        console.log('历史记录:', data.messages)
        alert('历史记录已加载')
      } else {
        console.error('获取历史失败:', data.error)
        alert('获取历史失败')
      }
    } catch (error) {
      console.error('获取历史记录失败:', error)
      alert('获取历史记录失败，后端接口可能未实现')
    }
  }

  // 【修改】Stop按钮 - 停止当前对话
  const handleStop = () => {
    // 停止加载状态
    setIsLoading(false)
    console.log('用户停止了对话')
  }

  // 【修改】New按钮 - 开始新会话（需要后端新建 POST /api/chat/new_session 接口）
  const handleNewChat = async () => {
    try {
      // ⚠️ 注意：此接口后端尚未实现，需要在 appProduction.py 中添加
      const response = await fetch('/api/chat/new_session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: 'default_user'
        })
      })
      
      const data = await response.json()
      if (data.success) {
        // 重置所有状态
        setSessionId(data.session_id)
        setMessages([])
        setInputValue('')
        setShowProductRecommendation(false)
        setShowOrderConfirm(false)
        setShowPaymentConfirm(false)
        setShowOrderSuccess(false)
        setShowOrderTracking(false)
        setShowBargain(false)
        setShowBargainMessage(false)
        console.log('新会话已创建:', data.session_id)
      }
    } catch (error) {
      console.error('创建新会话失败:', error)
      // 即使后端不支持，也在前端重置状态
      setMessages([])
      setInputValue('')
      setShowProductRecommendation(false)
      setShowOrderConfirm(false)
      setShowPaymentConfirm(false)
      setShowOrderSuccess(false)
      setShowOrderTracking(false)
      setShowBargain(false)
      setShowBargainMessage(false)
      alert('已重置会话（后端接口未实现，仅前端重置）')
    }
  }

  const handleOtherChoices = () => {
    // Other choices logic here
  }

  // 【修改】Bargain按钮 - 调用后端砍价算法
  const handleBargain = async () => {
    try {
      // 设置加载状态
      setIsLoading(true)
      
      // 【核心】发送 POST 请求到后端 appProduction.py 的 /api/bargain 接口
      const response = await fetch('/api/bargain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          original_price: itemPrice,  // 发送当前商品价格作为原价
          product_name: 'Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor',
          product_id: 'product_123',
          user_id: 'default_user'
        })
      })

      // 检查 HTTP 响应状态
      if (!response.ok) {
        throw new Error(`砍价请求失败: ${response.status}`)
      }

      // 解析后端返回的 JSON 数据
      const data = await response.json()
      console.log('砍价后端响应:', data)

      // 根据后端返回的 success 字段判断是否成功
      if (data.success) {
        // 【核心】使用后端返回的砍价后价格更新砍价状态
        setBargainedItemPrice(data.bargained_price)  // 设置砍价后的商品价格
        setBargainedTotalPrice(data.total_price)     // 设置砍价后的总价（含服务费）
        
        // 显示砍价消息和砍价卡片
        setShowBargainMessage(true)
        setShowBargain(true)
        
        console.log(`✅ 砍价成功 - 原价: $${data.original_price}, 砍价后: $${data.bargained_price}, 节省: $${data.savings}`)
      } else {
        // 失败：显示错误信息
        console.error('砍价失败:', data.error)
        alert(data.error || '砍价失败，请稍后重试')
        
        // 即使失败也显示砍价页面，使用默认折扣
        setBargainedItemPrice(71.99)
        setBargainedTotalPrice(72.79)
        setShowBargainMessage(true)
        setShowBargain(true)
      }

    } catch (error) {
      // 捕获并处理错误
      console.error('砍价请求失败:', error)
      alert('砍价请求失败，请检查后端服务是否启动')
      
      // 使用前端模拟的砍价价格
      setBargainedItemPrice(71.99)
      setBargainedTotalPrice(72.79)
      setShowBargainMessage(true)
      setShowBargain(true)
    } finally {
      // 无论成功失败，都要取消加载状态
      setIsLoading(false)
    }
  }

  const handleBackFromBargain = () => {
    setShowBargain(false)
    setShowBargainMessage(false)
  }

  const handleConfirmBargain = () => {
    // 从bargain页面跳转到订单确认页面，使用砍价后的价格
    setItemPrice(bargainedItemPrice)
    setTotalPrice(bargainedTotalPrice)
    setShowBargain(false)
    setShowBargainMessage(false)
    setShowOrderConfirm(true)
  }

  // 【修改】Order按钮 - 创建订单（需要后端新建 POST /api/orders/create 接口）
  const handleOrder = async () => {
    try {
      setIsLoading(true)
      
      // 【修改】使用状态变量中的价格，不再需要本地变量
      const isBargain = showBargain  // 保存当前的 bargain 状态
      
      // 关闭 bargain 页面（如果在 bargain 页面）
      if (showBargain) {
        setShowBargain(false)
      }
      
      // ⚠️ 注意：此接口后端尚未实现，需要在 appProduction.py 中添加
      const response = await fetch('/api/orders/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: 'default_user',
          product_id: currentProduct?.id || 'product_123',
          product_name: 'Christmas Tree',
          quantity: 1,
          price: itemPrice,
          total_amount: totalPrice,
          is_bargain: isBargain,
          shipping_address: 'Room 104, Anju Garden',
          contact: '15602901221'
        })
      })

      const data = await response.json()
      if (data.success) {
        setOrderData(data.order)
        setShowOrderConfirm(true)
        console.log('订单创建成功:', data.order)
      } else {
        console.error('创建订单失败:', data.error)
        // 即使接口不存在，也显示订单确认页面（使用模拟数据）
        setShowOrderConfirm(true)
      }
    } catch (error) {
      console.error('创建订单失败:', error)
      // 后端接口未实现，使用前端模拟
      setShowOrderConfirm(true)
      alert('订单创建（模拟），后端接口未实现')
    } finally {
      setIsLoading(false)
    }
  }

  const handleBackToProduct = () => {
    setShowOrderConfirm(false)
  }

  // 【修改】Confirm and Pay按钮 - 确认支付（需要后端新建 POST /api/payment/confirm 接口）
  const handleConfirmAndPay = async () => {
    try {
      setIsLoading(true)
      
      // ⚠️ 注意：此接口后端尚未实现，需要在 appProduction.py 中添加
      const response = await fetch('/api/payment/confirm', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          order_id: orderData?.order_id || 'order_123',
          payment_method: 'alipay',
          amount: totalPrice
        })
      })

      const data = await response.json()
      if (data.success) {
        setShowPaymentConfirm(true)
        console.log('支付已发起:', data.payment)
      } else {
        console.error('支付发起失败:', data.error)
        setShowPaymentConfirm(true)  // 即使失败也显示支付页面
      }
    } catch (error) {
      console.error('支付确认失败:', error)
      // 后端接口未实现，使用前端模拟
      setShowPaymentConfirm(true)
      alert('支付页面（模拟），后端接口未实现')
    } finally {
      setIsLoading(false)
    }
  }

  const handleBackToOrder = () => {
    setShowPaymentConfirm(false)
  }

  // 【修改】View Order按钮 - 从聊天内容进入订单页面（显示返回键）
  const handleViewOrder = async () => {
    try {
      const orderId = orderData?.order_id || 'order_123'
      
      // ⚠️ 注意：此接口后端尚未实现，需要在 appProduction.py 中添加
      const response = await fetch(`/api/orders/${orderId}`)
      const data = await response.json()
      
      if (data.success) {
        setOrderData(data.order)
        // 调用回调函数，让App.tsx设置显示返回键
        if (onNavigateToOrdersWithBack) {
          onNavigateToOrdersWithBack()
        } else {
          setShowOrderTracking(true)
        }
        console.log('订单详情:', data.order)
      } else {
        console.error('获取订单详情失败:', data.error)
        if (onNavigateToOrdersWithBack) {
          onNavigateToOrdersWithBack()
        } else {
          setShowOrderTracking(true)
        }
      }
    } catch (error) {
      console.error('获取订单详情失败:', error)
      // 后端接口未实现，从聊天内容进入，应该显示返回键
      if (onNavigateToOrdersWithBack) {
        onNavigateToOrdersWithBack()
      } else {
        setShowOrderTracking(true)
      }
      alert('订单追踪页面（模拟），后端接口未实现')
    }
  }

  const handleBackToChat = () => {
    setShowOrderTracking(false)
  }

  // 【新增】导航栏点击处理
  const handleNavHomeClick = (e: React.MouseEvent) => {
    e.preventDefault()
    if (onHomeClick) {
      onHomeClick()
    }
  }

  const handleNavOPCClick = (e: React.MouseEvent) => {
    e.preventDefault()
    if (onOPCClick) {
      onOPCClick()
    }
  }

  const handleNavAgentsClick = (e: React.MouseEvent) => {
    e.preventDefault()
    if (onAgentsClick) {
      onAgentsClick()
    }
  }

  // 【修改】处理Order导航按钮点击 - 从导航栏进入，不显示返回键
  const handleNavOrderClick = (e: React.MouseEvent) => {
    e.preventDefault()
    // 直接切换到orderTracking视图，不调用回调（因为是导航栏点击，不需要返回键）
    setShowOrderTracking(true)
  }

  // 【修改】底部输入框发送消息 - 开始新对话（和HomePage一样）
  const handleSendMessage = async () => {
    // 1. 验证输入不为空
    if (!inputValue.trim()) {
      alert('请输入消息内容')
      return
    }

    try {
      // 2. 设置加载状态
      setIsLoading(true)
      
      // 保存用户输入
      const newUserMessage = inputValue

      // 3. 【核心】发送 POST 请求到后端 appProduction.py 的 /api/chat 接口
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: inputValue,
          user_id: 'default_user',
          session_id: null,  // 新对话不使用旧的session_id
          timestamp: new Date().toISOString()
        })
      })

      // 4. 检查 HTTP 响应状态
      if (!response.ok) {
        throw new Error(`请求失败: ${response.status}`)
      }

      // 5. 解析后端返回的 JSON 数据
      const data = await response.json()
      console.log('后端响应:', data)

      // 6. 根据后端返回的 success 字段判断是否成功
      if (data.success) {
        // 更新当前用户消息
        setCurrentUserMessage(newUserMessage)
        
        // 重置所有状态，开始新对话
        setShowProductRecommendation(false)
        setShowOrderConfirm(false)
        setShowPaymentConfirm(false)
        setShowOrderSuccess(false)
        setShowOrderTracking(false)
        setShowBargain(false)
        setShowBargainMessage(false)
        
        // 清空输入框
        setInputValue('')
        
        // 5秒后显示商品推荐
        setTimeout(() => {
          setShowProductRecommendation(true)
        }, 5000)
        
        console.log('消息发送成功，工作流状态:', data.workflow_state)
      } else {
        // 失败：显示错误信息
        alert(data.error || '发送失败，请稍后重试')
      }

    } catch (error) {
      // 7. 捕获并处理错误
      console.error('发送消息失败:', error)
      alert('发送失败，请检查后端服务是否启动')
    } finally {
      // 8. 无论成功失败，都要取消加载状态
      setIsLoading(false)
    }
  }

  return (
    <div className="chatpage-container">
      {/* Header Navigation */}
      <header className="header">
        {/* 条件显示返回按钮：只在从对话流程进入Order页面时显示 */}
        {showOrderBackButton && showOrderTracking && (
          <button onClick={onBackFromOrder} className="back-button-header">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 15L7 10L12 5" stroke="#000" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </button>
        )}
        <nav className="nav">
          <a href="#" className={`nav-link ${!showOrderTracking ? 'active' : ''}`} onClick={handleNavHomeClick}>Home</a>
          <a href="#" className="nav-link" onClick={handleNavAgentsClick}>Agents</a>
          <a href="#" className={`nav-link ${showOrderTracking ? 'active' : ''}`} onClick={handleNavOrderClick}>Order</a>
          <a href="#" className="nav-link" onClick={handleNavOPCClick}>OPC</a>
        </nav>
        <div className="user-profile" onClick={onNavigateToUserConfig}>
          <img src="/user.png" alt="User" width="35" height="35" style={{ objectFit: 'contain' }} />
        </div>
      </header>

      {/* Chat Content */}
      <main className="chat-content">
        {showOrderTracking ? (
          <div className="order-tracking-page">
            <div className="order-tracking-section">
              
              <div className="order-tracking-card">
                <div className="order-tracking-product">
                  <h2 className="order-tracking-section-title">Ordered and Paid</h2>
                  <div className="order-tracking-product-image">
                    <img src="/1767011307409.jpg" alt="Christmas Tree" />
                  </div>
                  <div className="order-tracking-product-info">
                    <h3 className="order-tracking-product-title">Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor w/Dense Branches, Easy Assembly, Metal Base</h3>
                    <div className="order-tracking-product-details">
                      <div className="order-tracking-amount-and-quantity">
                        <div className="order-tracking-detail-item">
                          <span>Item amount:</span>
                          <span>${itemPrice}</span>
                        </div>
                        <div className="order-tracking-detail-item">
                          <span>Total amount:</span>
                          <span>${totalPrice}</span>
                        </div>
                        <div className="order-tracking-detail-item">
                          <span>Quantity:</span>
                          <span>1</span>
                        </div>
                      </div>
                      <div className="order-tracking-address-and-contact">
                        <div className="order-tracking-detail-item">
                          <span>Shipping address:</span>
                          <span>Room 104, Anju Garden</span>
                        </div>
                        <div className="order-tracking-detail-item">
                          <span>Contact:</span>
                          <span>15602901221</span>
                        </div>
                      </div>
                    </div>
                    <div className="order-tracking-actions">
                      <button className="btn-order-cancel">Cancel</button>
                      <button className="btn-order-contact">Contact</button>
                    </div>
                  </div>
                </div>
                <div className="order-tracking-timeline">
                  <div className="timeline-progress-bar-wrapper">
                    <div className="timeline-progress-bar">
                      <div className="timeline-progress-fill"></div>
                    </div>
                  </div>
                  <div className="timeline-agent-completed-and-not-completed">
                    <div className="timeline-agent completed">
                      <div className="timeline-agent-icon">
                        <img src="/your-agent.jpg" alt="You" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">You</div>
                        <div className="timeline-agent-status">created order and paid on 20 Dec</div>
                      </div>
                    </div>
                    {/*<div className="timeline-connector completed"></div>*/}
                    <div className="timeline-agent completed">
                      <div className="timeline-agent-icon">
                        <img src="/1767092525632.jpg" alt="Alipay" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Alipay</div>
                        <div className="timeline-agent-status">received payment and created hashed time lock contract on 20 Dec</div>
                      </div>
                    </div>
                    
                    <div className="timeline-agent">
                      <div className="timeline-agent-icon">
                        <img src="/1767011321984.jpg" alt="Holiday Essence" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Holiday Essence</div>
                        <div className="timeline-agent-status">will send the item to logistic agent on 20 Dec</div>
                      </div>
                    </div>
                    
                    <div className="timeline-agent">
                      <div className="timeline-agent-icon">
                        <img src="/sf.jpg" alt="Shunfeng Express" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Shunfeng Express</div>
                        <div className="timeline-agent-status">will receive and deliver the item on 23 Dec</div>
                      </div>
                    </div>
                    
                    <div className="timeline-agent">
                      <div className="timeline-agent-icon-group">
                        <img src="/1767092689903.jpg" alt="Notary" className="timeline-agent-logo-small" />
                        <img src="/1767092715253.jpg" alt="E-commerce DAO" className="timeline-agent-logo-small" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Shenzhen Notary and E-commerce DAO</div>
                        <div className="timeline-agent-status">will involve and judge if any disputes happen</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="order-tracking-section">
              
              <div className="order-tracking-card">
                <div className="order-tracking-product">
                  <h2 className="order-tracking-section-title">Delivered</h2>
                  <div className="order-tracking-product-image">
                    <img src="/lexar.png" alt="Lexar Card" />
                  </div>
                  <div className="order-tracking-product-info">
                    <h3 className="order-tracking-product-title">Lexar LCXEXP4512G-RNENG Professional Gold Cfexpress 512gb 4.0 Type B Card</h3>
                    <div className="order-tracking-product-details">
                      <div className="order-tracking-amount-and-quantity">
                        <div className="order-tracking-detail-item">
                          <span>Item amount:</span>
                          <span>$249.99</span>
                        </div>
                        <div className="order-tracking-detail-item">
                          <span>Total amount:</span>
                          <span>$252.5</span>
                        </div>
                        <div className="order-tracking-detail-item">
                          <span>Quantity:</span>
                          <span>1</span>
                        </div>
                      </div>
                      <div className="order-tracking-address-and-contact">
                        <div className="order-tracking-detail-item">
                          <span>Shipping address:</span>
                          <span>Room 104, Anju Garden</span>
                        </div>
                        <div className="order-tracking-detail-item">
                          <span>Contact:</span>
                          <span>15602901221</span>
                        </div>
                      </div>
                    </div>
                    <div className="order-tracking-actions">
                      <button className="btn-order-confirm-action">Confirm</button>
                      <button className="btn-order-contact">Return</button>
                      <button className="btn-order-contact">Contact</button>
                      <button className="btn-order-contact">Dispute</button>
                    </div>
                  </div>
                </div>
                <div className="order-tracking-timeline">
                  <div className="timeline-progress-bar-wrapper">
                    <div className="timeline-progress-bar">
                      <div className="timeline-progress-fill"></div>
                    </div>
                  </div>
                  <div className="timeline-agent-completed-and-not-completed">
                    <div className="timeline-agent completed">
                      <div className="timeline-agent-icon">
                        <img src="/1767011321984.jpg" alt="Holiday Essence" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Holiday Essence</div>
                        <div className="timeline-agent-status">sent the item to logistic agent on 8 Dec</div>
                      </div>
                    </div>
                    
                    <div className="timeline-agent completed">
                      <div className="timeline-agent-icon">
                        <img src="/sf.jpg" alt="Shunfeng Express" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Shunfeng Express</div>
                        <div className="timeline-agent-status">received and delivered the item on 10 Dec</div>
                      </div>
                    </div>
                    
                    <div className="timeline-agent">
                      <div className="timeline-agent-icon">
                        <img src="/your-agent.jpg" alt="You" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">You</div>
                        <div className="timeline-agent-status">need to confirm the order</div>
                      </div>
                    </div>
                    
                    <div className="timeline-agent">
                      <div className="timeline-agent-icon">
                        <img src="/1767092525632.jpg" alt="Alipay" className="timeline-agent-logo" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Alipay</div>
                        <div className="timeline-agent-status">will unlock the contract and send your payment to seller</div>
                      </div>
                    </div>
                    
                    <div className="timeline-agent">
                      <div className="timeline-agent-icon-group">
                        <img src="/1767092689903.jpg" alt="Notary" className="timeline-agent-logo-small" />
                        <img src="/1767092715253.jpg" alt="E-commerce DAO" className="timeline-agent-logo-small" />
                      </div>
                      <div className="timeline-agent-info">
                        <div className="timeline-agent-name">Shenzhen Notary and E-commerce DAO</div>
                        <div className="timeline-agent-status">will involve and judge if any disputes happen</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ) : (
        <div className="chat-messages">
          <div className="message user-message">
            {/* 【修改】显示当前用户消息（来自HomePage或底部输入框）*/}
            <div className="message-bubble user-bubble">
              {currentUserMessage}
            </div>
          </div>

          <div className="message assistant-message">
              {showOrderSuccess ? (
              <div className="order-success-card">
                <div className="order-success-header">
                  <div className="order-success-title-row">
                    <h2 className="order-success-title">Well done! You have bought the item and created the order.</h2>
                    <div className="order-success-checkmark">
                      {/*}
                      <svg width="48" height="48" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="24" cy="24" r="24" fill="#4caf50"/>
                        <path d="M16 24L22 30L32 18" stroke="#ffffff" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>*/}
                      <img src="/bingo.jpg" width="70" height="70" />
                    </div>
                  </div>
                  <div className="order-success-savings">
                    You have saved $6.4 from direct agent trading!
                  </div>
                </div>
                <div className="order-success-content">
                  <div className="order-success-product-section">
                    <div className="order-success-product-image">
                      <img src="/1767011307409.jpg" alt="Christmas Tree" />
                    </div>
                    <div className="order-success-product-info">
                      <h3 className="order-success-product-title">Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor w/Dense Branches, Easy Assembly, Metal Base</h3>
                      <div className="order-success-product-and-agent"> {/* 新增父容器 */}
                        <div className="order-success-details">
                          <div className="order-success-detail-row">
                            <span><strong>Item amount:&nbsp;</strong></span>
                            <span className="order-success-detail-value">${itemPrice}</span>
                          </div>
                          <div className="order-success-detail-row">
                            <span><strong>Total amount:&nbsp;</strong></span>
                            <span className="order-success-detail-value">${totalPrice}</span>
                          </div>
                          <div className="order-success-detail-row">
                            <span><strong>Shipping address:&nbsp;</strong></span>
                            <span>Room 104, Anju Garden</span>
                          </div>
                          <div className="order-success-detail-row">
                            <span><strong>Contact:&nbsp;</strong></span>
                            <span>15602901221</span>
                          </div>
                          <div className="order-success-detail-row">
                            <span><strong>Estimated arrival time:&nbsp;</strong></span>
                            <span>3pm~5pm, 22 Dec 2025</span>
                          </div>
                        </div>

                        <div className="order-success-agents">
                          <div className="order-success-agent-item">
                            <span className="order-success-agent-label">Seller agent:</span>
                            <div className="order-success-agent-info">
                              <img src="/1767011321984.jpg" alt="Holiday Essence" className="order-success-agent-logo" />
                              <span>Holiday Essence</span>
                            </div>
                          </div>
                          <div className="order-success-agent-item">
                            <span className="order-success-agent-label">Payment agent:</span>
                            <div className="order-success-agent-info">
                              <img src="/1767092525632.jpg" alt="Alipay" className="order-success-agent-logo" />
                              <span>Alipay</span>
                            </div>
                          </div>
                          <div className="order-success-agent-item">
                            <span className="order-success-agent-label">Arbitration agent:</span>
                            <div className="order-success-agent-list">
                              <div className="order-success-agent-info">
                                <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg" className="order-success-agent-icon">
                                  <circle cx="10" cy="7" r="3" stroke="#666" strokeWidth="1.5" fill="none"/>
                                  <path d="M3 18c0-3.314 3.134-6 7-6s7 2.686 7 6" stroke="#666" strokeWidth="1.5" strokeLinecap="round"/>
                                </svg>
                                <span>Shenzhen Notary</span>
                              </div>
                              <div className="order-success-agent-info">
                                <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg" className="order-success-agent-icon">
                                  <circle cx="6" cy="6" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                                  <circle cx="14" cy="6" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                                  <circle cx="10" cy="14" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                                  <path d="M6 8L10 12M10 12L14 8" stroke="#666" strokeWidth="1.5" strokeLinecap="round"/>
                                </svg>
                                <span>E-commerce DAO</span>
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>

                    </div>

                  </div>

                  <div className="order-success-actions">
                    <button className="btn-order-success-share">Share</button>
                    <button className="btn-order-success-favourite">Add to favourite</button>
                    <button onClick={handleViewOrder} className="btn-order-success-view">View order</button>
                  </div>
                </div>
              </div>
            ) : showPaymentConfirm ? (
              <div className="payment-confirm-card">
                <div className="payment-confirm-header">
                  <button onClick={handleBackToOrder} className="payment-back-button">
                    <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M12 15L7 10L12 5" stroke="#000" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </button>
                  <div className="payment-header-content">
                    <img src="/1767092525632.jpg" alt="Alipay" className="payment-header-logo" />
                    <span className="payment-header-text">支付宝</span>
                    <span className="payment-header-divider">|</span>
                    <span className="payment-header-text">我的收银台</span>
                  </div>
                </div>
                <div className="payment-confirm-body">
                  <div className="payment-order-info">
                    <div className="payment-order-text">
                      正在使用即时到账交易<span className="payment-help-icon">[?]</span>
                    </div>
                    <div className="payment-order-text">
                      当当订单 收款方:*当网
                    </div>
                  </div>
                  <div className="payment-main-section">
                    <div className="payment-qr-section">
                      <div className="payment-qr-label">扫一扫付款(元)</div>
                      <div className="payment-amount-large">{totalPrice}</div>
                      <div className="payment-qr-code">
                        <div className="qr-code-placeholder">
                          <img src="/1767092525632.jpg" alt="Alipay QR" className="qr-alipay-logo" />
                        </div>
                      </div>
                      <div className="payment-scan-hint">
                        <div className="scan-hint-item">
                          <span className="scan-hint-icon">□</span>
                          <span>打开手机支付宝</span>
                        </div>
                        <div className="scan-hint-item">
                          <span className="scan-hint-icon">□</span>
                          <span>扫一扫继续付款</span>
                        </div>
                      </div>
                      <div className="payment-download-hint">
                        首次使用请下载手机支付宝
                      </div>
                    </div>
                    <div className="payment-sidebar">
                      <div className="payment-sidebar-amount">{totalPrice}元</div>
                      <div className="payment-sidebar-title">订单详情</div>
                      <div className="payment-sidebar-icon">
                        <svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                          <rect width="40" height="40" rx="4" fill="#f0f0f0"/>
                          <rect x="8" y="8" width="24" height="18" rx="2" fill="#0066cc"/>
                          <rect x="12" y="12" width="16" height="2" fill="#fff"/>
                          <rect x="12" y="16" width="12" height="2" fill="#fff"/>
                          <rect x="12" y="20" width="16" height="2" fill="#fff"/>
                        </svg>
                        <img src="/1767092525632.jpg" alt="Alipay" className="sidebar-alipay-logo" />
                      </div>
                      <button className="payment-login-button">
                        &lt;登录账户付款
                      </button>
                    </div>
                  </div>
                  <div className="payment-footer">
                    <div className="payment-icp">ICP证:合字B2-20190046</div>
                    <div className="payment-security-logos">
                      <span className="security-logo">VeriSign</span>
                      <span className="security-logo">Verified by Visa</span>
                      <span className="security-logo">MasterCard SecureCode</span>
                      <span className="security-logo">JCB J/Secure</span>
                    </div>
                  </div>
                </div>
              </div>
            ) : showOrderConfirm ? (
              <div className="order-confirm-card">
                <h2 className="order-confirm-title">Glad to match your choice! Please confirm your order:</h2>
                <div className="order-confirm-content">
                  <div className="order-product-section">
                    <div className="order-product-image">
                      <img src="/1767011307409.jpg" alt="Christmas Tree" />
                    </div>
                    <div className="order-product-info">
                      <h3 className="order-product-title">Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor w/Dense Branches, Easy Assembly, Metal Base</h3>
                      <div className="order-product-header">
                        <div className="order-product-header-row">
                          <div className="order-product-header-left">
                            <div className="order-product-price">${itemPrice}</div>
                            <div className="order-product-rating">
                              <div className="stars-container">
                                <span className="star star-filled">★</span>
                                <span className="star star-filled">★</span>
                                <span className="star star-filled">★</span>
                                <span className="star star-filled">★</span>
                                <span className="star star-half">
                                  <span className="star-outline">★</span>
                                  <span className="star-fill">★</span>
                                </span>
                              </div>
                              <span className="rating-value">4.5</span>
                            </div>
                          </div>
                          <div className="order-product-header-right">
                            <div className="order-seller-info">
                              <div className="seller-text">Directly bought from</div>
                              <div className="seller-logo-row">
                                <div className="seller-logo-circle">
                                  <img src="/1767011321984.jpg" alt="Holiday Essence" width="32" height="32" style={{ borderRadius: '50%', objectFit: 'cover' }} />
                                </div>
                                <div className="seller-text">
                                  <div><strong>Holiday Essence</strong></div>
                                  <div><strong>seller agent</strong></div>
                                </div>
                              </div>
                            </div>
                          </div>
                        </div>
                        <div className="order-product-info-bottom">
                          <div className="order-delivery-info">
                            <div>Free delivery</div>
                            <div>3 days shipping time</div>
                            <div>7-day free return</div>
                          </div>
                          <div className="order-specs">
                            <div><span className="spec-label"><strong>Size:</strong></span> 6"D x 29"W x 48"H</div>
                            <div><span className="spec-label"><strong>Material:</strong></span> Polyvinyl Chloride</div>
                            <div><span className="spec-label"><strong>Weight:</strong></span> 1.59 Kilograms</div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="order-sections">
                    <div className="order-section">
                      <h4 className="order-section-title">Payment</h4>
                      <div className="order-section-content">
                        <div className="order-amount-row">
                          <span>Total amount:</span>
                          <span className="order-amount-value">${totalPrice}</span>
                        </div>
                        <div className="order-amount-row">
                          <span>Agent fees:</span>
                          <span>$0.8</span>
                        </div>
                        <div className="order-payment-agents">
                          <div className="order-section-label">Payment agent:</div>
                          <div className="payment-option">
                            <input type="radio" name="payment" id="alipay" defaultChecked />
                            <label htmlFor="alipay">
                              <img src="/1767092525632.jpg" alt="Alipay" className="payment-icon" />
                              <span className="checkmark">✓</span>
                              Alipay
                            </label>
                          </div>
                          <div className="payment-option">
                            <input type="radio" name="payment" id="stablecoin" />
                            <label htmlFor="stablecoin">Stablecoin</label>
                          </div>
                          <div className="payment-option">
                            <span className="payment-others">Others...</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    <div className="order-section">
                      <h4 className="order-section-title">Shipping</h4>
                      <div className="order-section-content">
                        <div className="shipping-detail">
                          <div className="order-section-label">Shipping address:</div>
                          <div>Room 104, Anju Garden</div>
                        </div>
                        <div className="shipping-detail">
                          <div className="order-section-label">Contact:</div>
                          <div>15602901221</div>
                        </div>
                        <div className="shipping-detail">
                          <div className="order-section-label">Logistics agent:</div>
                          <div>Shunfeng Express</div>
                        </div>
                        <div className="shipping-detail">
                          <div className="order-section-label">Estimated arrival time:</div>
                          <div>3pm~5pm, 22 Dec 2025</div>
                        </div>
                      </div>
                    </div>
                    <div className="order-section">
                      <h4 className="order-section-title">Arbitration</h4>
                      <div className="order-section-content">
                        <div className="arbitration-table">
                          <div className="arbitration-header">
                            <div className="arbitration-col">Arbitration agent</div>
                            <div className="arbitration-col">Seller</div>
                          </div>
                          <div className="arbitration-row">
                            <div className="arbitration-col">
                              <img src="/1767092608604.jpg" alt="Amazon" className="arbitration-icon" />
                              <span>Amazon</span>
                            </div>
                            <div className="arbitration-col">
                              <input type="checkbox" defaultChecked />
                            </div>
                          </div>
                          <div className="arbitration-row">
                            <div className="arbitration-col">
                              <img src="/1767092656698.jpg" alt="Taobao" className="arbitration-icon" />
                              <span>Taobao</span>
                            </div>
                            <div className="arbitration-col">
                              <input type="checkbox" defaultChecked />
                            </div>
                          </div>
                          <div className="arbitration-row">
                            <div className="arbitration-col">
                              <img src="/1767092689903.jpg" alt="Shenzhen Notary" className="arbitration-icon" />
                              <span>Shenzhen Notary</span>
                            </div>
                            <div className="arbitration-col">
                              <input type="checkbox" defaultChecked />
                            </div>
                          </div>
                          <div className="arbitration-row">
                            <div className="arbitration-col">
                              <img src="/1767092715253.jpg" alt="E-commerce DAO" className="arbitration-icon" />
                              <span>E-commerce DAO</span>
                            </div>
                            <div className="arbitration-col">
                              <input type="checkbox" defaultChecked />
                            </div>
                          </div>
                          <div className="arbitration-row">
                            <div className="arbitration-col">
                              <span className="arbitration-others">Others...</span>
                            </div>
                            <div className="arbitration-col">
                              <span className="arbitration-others">Others...</span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="order-confirm-actions">
                    <button onClick={handleBackToProduct} className="btn-order-back">
                      <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M12 15L7 10L12 5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                      Back
                    </button>
                    <button onClick={handleBargain} className="btn-order-bargain">
                      {/*
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M3 3H5L5.4 5M7 13H17L21 5H5.4M7 13L5.4 5M7 13L4.7 15.3C4.3 15.7 4.6 16.5 5.1 16.5H17M17 13V17C17 18.1 17.9 19 19 19C20.1 19 21 18.1 21 17V13M9 19.5C9.8 19.5 10.5 20.2 10.5 21C10.5 21.8 9.8 22.5 9 22.5C8.2 22.5 7.5 21.8 7.5 21C7.5 20.2 8.2 19.5 9 19.5ZM20 19.5C20.8 19.5 21.5 20.2 21.5 21C21.5 21.8 20.8 22.5 20 22.5C19.2 22.5 18.5 21.8 18.5 21C18.5 20.2 19.2 19.5 20 19.5Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>*/}
                      Bargain
                    </button>
                    <button onClick={handleConfirmAndPay} className="btn-order-confirm">
                      Confirm and Pay
                    </button>
                  </div>
                </div>
              </div>
            ) : !showProductRecommendation ? (
              <div className="message-bubble assistant-bubble">
                Yes as Christmas is coming, and John is your good friend, giving him a Christmas gift is a good idea! Based on your budget and relationship with John, I think a <strong>Christmas tree</strong> could be a good choice! Let me search for the most suitable Christmas tree for you to buy. Feel free to stop me if you have any other ideas.
                
                <div className="search-status">
                  <div className="status-row">
                    <span className="status-text">find 38 agents...</span>
                    <span className="status-icon">*</span>
                    <span className="status-text">search for 249 items...</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill"></div>
                  </div>
                  <div className="status-text">find and search for Holiday Essence seller agent...</div>
                </div>
              </div>
            ) : (
              <div className="product-recommendation">
                <div className="recommendation-text">
                  Yes as Christmas is coming, and John is your good friend, giving him a Christmas gift is a good idea! Based on your budget and relationship with John, I think a <strong>Christmas tree</strong> could be a good choice! We find and think this is maybe the most suitable for you to buy. Feel free to have a look and consider:
                </div>
                <div className="product-card">
                  <div className="product-image-and-details">
                    <div className="product-image">
                    <img src="/1767011307409.jpg" alt="Christmas Tree" style={{ width: '100%', height: '100%', objectFit: 'cover', borderRadius: '8px' }} />
                  </div>
                  <div className="product-details">
                    <h3 className="product-title">Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor w/Dense Branches, Easy Assembly, Metal Base</h3>
                    <div className="product-header-row">
                      <div className="product-header-left">
                        <div className="product-price">${itemPrice}</div>
                        <div className="product-rating">
                          <div className="stars-container">
                            <span className="star star-filled">★</span>
                            <span className="star star-filled">★</span>
                            <span className="star star-filled">★</span>
                            <span className="star star-filled">★</span>
                            <span className="star star-half">
                              <span className="star-outline">★</span>
                              <span className="star-fill">★</span>
                            </span>
                          </div>
                          <span className="rating-value">4.5</span>
                        </div>
                      </div>
                      <div className="seller-info">
                        <div className="seller-text">Directly bought from</div>
                        <div className="seller-logo-and-text">
                          <div className="seller-logo-circle">
                           <img src="/1767011321984.jpg" alt="Holiday Essence" width="32" height="32" style={{ borderRadius: '50%', objectFit: 'cover' }} />
                          </div>
                          <div className="seller-text">
                            <div><strong>Holiday Essence</strong></div>
                            <div><strong>seller agent</strong></div>
                          </div>
                        </div>
                      </div>
                        
                    </div>
                    <div className="product-info-row">
                      <div className="shipping-info">
                        <div>Free delivery</div>
                        <div>3 days shipping time</div>
                        <div>7-day free return</div>
                      </div>
                      <div className="product-specs">
                        <div><strong>Size:</strong> 6"D x 29"W x 48"H</div>
                        <div><strong>Material:</strong> Polyvinyl Chloride</div>
                        <div><strong>Weight:</strong> 1.59 Kilograms</div>
                      </div>
                    </div>
                    </div>
                  
                  </div>

                  <div className="product-actions">
                      <button onClick={handleOtherChoices} className="btn-other">Other Choices</button>
                      <button onClick={handleBargain} className="btn-view">Bargain</button>
                      <button onClick={handleOrder} className="btn-order">Order &gt;</button>
                  </div>
                </div>
              </div>
            )}
          </div>
          
          {/* 用户砍价消息 - 单独显示在右侧 */}
          {showBargainMessage && (
            <div className="message user-message">
              <div className="message-bubble user-bubble">
                I can buy 2 trees together. I can also buy 5 Christmas tree ornaments. Could I get an discount?
              </div>
            </div>
          )}

          {/* 砍价后的商品卡片 */}
          {showBargain && (
            <div className="message assistant-message">
              <div className="product-recommendation">
                <div className="recommendation-text">
                   You can get 10% discount if you: <br />
                   1. Buy 2 trees together<br />
                   2. Buy some other stuff.
                </div>
                <div className="product-card">
                  <div className="product-image-and-details">
                    <div className="product-image">
                      <img src="/1767011307409.jpg" alt="Christmas Tree" style={{ width: '100%', height: '100%', objectFit: 'cover', borderRadius: '8px' }} />
                    </div>
                    <div className="product-details">
                      <h3 className="product-title">Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor w/Dense Branches, Easy Assembly, Metal Base</h3>
                      <div className="product-header-row">
                        <div className="product-header-left">
                          <div className="product-price">${bargainedItemPrice}</div>
                          <div className="product-rating">
                            <div className="stars-container">
                              <span className="star star-filled">★</span>
                              <span className="star star-filled">★</span>
                              <span className="star star-filled">★</span>
                              <span className="star star-filled">★</span>
                              <span className="star star-half">
                                <span className="star-outline">★</span>
                                <span className="star-fill">★</span>
                              </span>
                            </div>
                            <span className="rating-value">4.5</span>
                          </div>
                        </div>
                        <div className="seller-info">
                          <div className="seller-text">Directly bought from</div>
                          <div className="seller-logo-and-text">
                            <div className="seller-logo-circle">
                              <img src="/1767011321984.jpg" alt="Holiday Essence" width="32" height="32" style={{ borderRadius: '50%', objectFit: 'cover' }} />
                            </div>
                            <div className="seller-text">
                              <div><strong>Holiday Essence</strong></div>
                              <div><strong>seller agent</strong></div>
                            </div>
                          </div>
                        </div>
                      </div>
                      <div className="product-info-row">
                        <div className="shipping-info">
                          <div>Free delivery</div>
                          <div>3 days shipping time</div>
                          <div>7-day free return</div>
                        </div>
                        <div className="product-specs">
                          <div><strong>Size:</strong> 6"D x 29"W x 48"H</div>
                          <div><strong>Material:</strong> Polyvinyl Chloride</div>
                          <div><strong>Weight:</strong> 1.59 Kilograms</div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="product-actions">
                    <button onClick={handleBackFromBargain} className="btn-other">Back</button>
                    <button onClick={handleBackFromBargain} className="btn-view">Refuse</button>
                    <button onClick={handleConfirmBargain} className="btn-order">Accept and Order &gt;</button>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
        )}
      </main>

      {/* Footer Input Bar */}
      <footer className="chat-footer">
        {showOrderTracking ? (
          <>
            <div className="footer-left">
              <button onClick={handleHistory} className="btn-history">History</button>  {/*新建 历史按钮*/}
            </div>

            <div className="footer-center">
              {/*<svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" className="footer-mic">
                <path d="M12 1C10.34 1 9 2.34 9 4V12C9 13.66 10.34 15 12 15C13.66 15 15 13.66 15 12V4C15 2.34 13.66 1 12 1Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                <path d="M19 10V12C19 16.42 15.42 20 11 20M11 20V24M11 20H7" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>*/}
              <svg width="12" height="18" viewBox="0 0 12 18" fill="none" xmlns="http://www.w3.org/2000/svg" className="icon-mic">
                <path d="M0 8.69092V7.00586C0 6.83431 0.0608724 6.68766 0.182617 6.56592C0.304362 6.44417 0.451009 6.3833 0.622559 6.3833C0.799642 6.3833 0.949056 6.44417 1.0708 6.56592C1.19255 6.68766 1.25342 6.83431 1.25342 7.00586V8.64111C1.25342 9.58187 1.4471 10.4064 1.83447 11.1147C2.22184 11.8231 2.76693 12.3737 3.46973 12.7666C4.17253 13.154 4.99707 13.3477 5.94336 13.3477C6.88965 13.3477 7.71143 13.154 8.40869 12.7666C9.11149 12.3737 9.65658 11.8231 10.0439 11.1147C10.4313 10.4064 10.625 9.58187 10.625 8.64111V7.00586C10.625 6.83431 10.6859 6.68766 10.8076 6.56592C10.9294 6.44417 11.0788 6.3833 11.2559 6.3833C11.4274 6.3833 11.5741 6.44417 11.6958 6.56592C11.8175 6.68766 11.8784 6.83431 11.8784 7.00586V8.69092C11.8784 9.77555 11.6543 10.7384 11.2061 11.5796C10.7633 12.4207 10.1436 13.0959 9.34668 13.605C8.5498 14.1086 7.62288 14.4046 6.56592 14.4932V16.4272H9.64551C9.82259 16.4272 9.97201 16.4881 10.0938 16.6099C10.2155 16.7316 10.2764 16.881 10.2764 17.0581C10.2764 17.2297 10.2155 17.3763 10.0938 17.498C9.97201 17.6198 9.82259 17.6807 9.64551 17.6807H2.23291C2.05583 17.6807 1.90641 17.6198 1.78467 17.498C1.66292 17.3763 1.60205 17.2297 1.60205 17.0581C1.60205 16.881 1.66292 16.7316 1.78467 16.6099C1.90641 16.4881 2.05583 16.4272 2.23291 16.4272H5.3125V14.4932C4.25553 14.4046 3.32861 14.1086 2.53174 13.605C1.73486 13.0959 1.1123 12.4207 0.664062 11.5796C0.221354 10.7384 0 9.77555 0 8.69092ZM5.94336 11.563C5.38997 11.563 4.90576 11.4357 4.49072 11.1812C4.07568 10.9266 3.75195 10.5752 3.51953 10.127C3.28711 9.67318 3.1709 9.15023 3.1709 8.55811V3.00488C3.1709 2.41276 3.28711 1.89258 3.51953 1.44434C3.75195 0.99056 4.07568 0.636393 4.49072 0.381836C4.90576 0.127279 5.38997 0 5.94336 0C6.49121 0 6.97266 0.127279 7.3877 0.381836C7.80827 0.636393 8.132 0.99056 8.35889 1.44434C8.59131 1.89258 8.70752 2.41276 8.70752 3.00488V8.55811C8.70752 9.15023 8.59131 9.67318 8.35889 10.127C8.132 10.5752 7.80827 10.9266 7.3877 11.1812C6.97266 11.4357 6.49121 11.563 5.94336 11.563Z" fill="#999999"/>
              </svg>
              <input
                type="text"
                placeholder=""
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                className="footer-input"
                onKeyPress={(e) => {
                  // 【修改】支持按 Enter 键发送消息
                  if (e.key === 'Enter' && !isLoading) {
                    handleSendMessage()
                  }
                }}
                disabled={isLoading}  // 【修改】加载时禁用输入框
              />
              {/* 【修改】Start按钮改为发送消息 */}
              <button 
                onClick={handleSendMessage} 
                className="btn-start"
                disabled={isLoading}  // 【修改】加载时禁用按钮
              >
                {isLoading ? '发送中...' : 'Send'}
              </button>
            </div>
            <div className="footer-right">
              <button onClick={handleNewChat} className="btn-new">+ New</button>
            </div>
          </>
        ) : (
          <>
            <div className="footer-left">
              <button onClick={handleHistory} className="btn-history">History</button>  {/*新建 历史按钮*/}
            </div>
            <div className="footer-center">
              <svg width="12" height="18" viewBox="0 0 12 18" fill="none" xmlns="http://www.w3.org/2000/svg" className="icon-mic">
                <path d="M0 8.69092V7.00586C0 6.83431 0.0608724 6.68766 0.182617 6.56592C0.304362 6.44417 0.451009 6.3833 0.622559 6.3833C0.799642 6.3833 0.949056 6.44417 1.0708 6.56592C1.19255 6.68766 1.25342 6.83431 1.25342 7.00586V8.64111C1.25342 9.58187 1.4471 10.4064 1.83447 11.1147C2.22184 11.8231 2.76693 12.3737 3.46973 12.7666C4.17253 13.154 4.99707 13.3477 5.94336 13.3477C6.88965 13.3477 7.71143 13.154 8.40869 12.7666C9.11149 12.3737 9.65658 11.8231 10.0439 11.1147C10.4313 10.4064 10.625 9.58187 10.625 8.64111V7.00586C10.625 6.83431 10.6859 6.68766 10.8076 6.56592C10.9294 6.44417 11.0788 6.3833 11.2559 6.3833C11.4274 6.3833 11.5741 6.44417 11.6958 6.56592C11.8175 6.68766 11.8784 6.83431 11.8784 7.00586V8.69092C11.8784 9.77555 11.6543 10.7384 11.2061 11.5796C10.7633 12.4207 10.1436 13.0959 9.34668 13.605C8.5498 14.1086 7.62288 14.4046 6.56592 14.4932V16.4272H9.64551C9.82259 16.4272 9.97201 16.4881 10.0938 16.6099C10.2155 16.7316 10.2764 16.881 10.2764 17.0581C10.2764 17.2297 10.2155 17.3763 10.0938 17.498C9.97201 17.6198 9.82259 17.6807 9.64551 17.6807H2.23291C2.05583 17.6807 1.90641 17.6198 1.78467 17.498C1.66292 17.3763 1.60205 17.2297 1.60205 17.0581C1.60205 16.881 1.66292 16.7316 1.78467 16.6099C1.90641 16.4881 2.05583 16.4272 2.23291 16.4272H5.3125V14.4932C4.25553 14.4046 3.32861 14.1086 2.53174 13.605C1.73486 13.0959 1.1123 12.4207 0.664062 11.5796C0.221354 10.7384 0 9.77555 0 8.69092ZM5.94336 11.563C5.38997 11.563 4.90576 11.4357 4.49072 11.1812C4.07568 10.9266 3.75195 10.5752 3.51953 10.127C3.28711 9.67318 3.1709 9.15023 3.1709 8.55811V3.00488C3.1709 2.41276 3.28711 1.89258 3.51953 1.44434C3.75195 0.99056 4.07568 0.636393 4.49072 0.381836C4.90576 0.127279 5.38997 0 5.94336 0C6.49121 0 6.97266 0.127279 7.3877 0.381836C7.80827 0.636393 8.132 0.99056 8.35889 1.44434C8.59131 1.89258 8.70752 2.41276 8.70752 3.00488V8.55811C8.70752 9.15023 8.59131 9.67318 8.35889 10.127C8.132 10.5752 7.80827 10.9266 7.3877 11.1812C6.97266 11.4357 6.49121 11.563 5.94336 11.563Z" fill="#999999"/>
              </svg>
              <input
                type="text"
                placeholder=""
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                className="footer-input"
                onKeyPress={(e) => {
                  // 【修改】支持按 Enter 键发送消息
                  if (e.key === 'Enter' && !isLoading) {
                    handleSendMessage()
                  }
                }}
                disabled={isLoading}  // 【修改】加载时禁用输入框
              />
              {/* 【修改】根据加载状态显示不同按钮 */}
              {isLoading ? (
                <button onClick={handleStop} className="btn-stop">Processing...</button>
              ) : (
                <button 
                  onClick={handleSendMessage} 
                  className="btn-start"
                >
                  Send
                </button>
              )}
            </div>
            <div className="footer-right">
              <button onClick={handleNewChat} className="btn-new">+ New</button>
            </div>
          </>
        )}
      </footer>
    </div>
  )
}

export default ChatPage

