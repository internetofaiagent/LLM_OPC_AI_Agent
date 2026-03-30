import { useState } from 'react'
import './HomePage.css'

interface HomePageProps {
  // 【修改】onStartChat 现在接收一个 message 参数，用于传递用户输入
  onStartChat?: (message: string) => void

  // 【新增】跳转到用户配置页面的回调函数
  onNavigateToUserConfig?: () => void

  // 【新增】跳转到 Agents 页面的回调函数
  onNavigateToAgents?: () => void

  // 【新增】跳转到 OPC 页面的回调函数
  onNavigateToOpc?: () => void

  // 【新增】跳转到订单页面的回调函数
  onNavigateToOrders?: () => void
}

const HomePage = ({ onStartChat, onNavigateToUserConfig, onNavigateToAgents, onNavigateToOpc, onNavigateToOrders }: HomePageProps) => {
  const [inputValue, setInputValue] = useState('')
  // 【新增】添加加载状态，用于在发送请求时显示加载提示
  const [isLoading, setIsLoading] = useState(false)

  // 【修改】处理点击 Start 按钮：发送用户输入到后端 appProduction.py
  const handleStart = async () => {
    // 1. 验证输入不为空
    if (!inputValue.trim()) {
      alert('请输入您的需求')
      return
    }

    try {
      // 2. 设置加载状态
      setIsLoading(true)

      // 3. 【核心】发送 POST 请求到后端 appProduction.py 的 /api/chat 接口
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: inputValue,              // 用户在输入框输入的内容
          user_id: 'default_user',         
          session_id: null,              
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
        // 【修改】跳转到聊天页面时，传递用户输入的消息
        if (onStartChat) {
          onStartChat(inputValue)  // 将用户输入传递给父组件
        }
        
        // 成功后清空输入框（放在跳转之后，确保消息已传递）
        setInputValue('')
      } else {
        // 失败：显示错误信息
        alert(data.error || '处理失败，请稍后重试')
      }

    } catch (error) {
      // 7. 捕获并处理错误
      console.error('发送消息失败:', error)
      alert('发送失败，请检查网络连接或稍后重试')
    } finally {
      // 8. 无论成功失败，都要取消加载状态
      setIsLoading(false)
    }
  }

  return (
    <div className="homepage-container">
      {/* Header Navigation */}
      <header className="header">
        <div className="header-left-placeholder"></div>
        <nav className="nav">
          <a href="#" className="nav-link active">Home</a>
          <a href="#" className="nav-link" onClick={(e) => { e.preventDefault(); onNavigateToAgents?.(); }}>Agents</a>
          <a href="#" className="nav-link" onClick={(e) => { e.preventDefault(); onNavigateToOrders?.(); }}>Order</a>
          <a href="#" className="nav-link" onClick={(e) => { e.preventDefault(); onNavigateToOpc?.(); }}>OPC</a>
        </nav>
        <div className="user-profile" onClick={onNavigateToUserConfig}>
          <img src="/user.png" alt="User" width="35" height="35" style={{ objectFit: 'contain' }} />
        </div>
      </header>

      {/* Main AI Agent Section */}
      <main className="main-content">
        <div className="ai-agent-section">
          <h1 className="ai-title">Your AI agent is ready!</h1>
          <p className="ai-subtitle">Feel free to inform your demand and raise any request</p>
          <div className="ai-input-container">
            <div className="ai-input-icons">
              <svg width="12" height="18" viewBox="0 0 12 18" fill="none" xmlns="http://www.w3.org/2000/svg" className="icon-mic">
                <path d="M0 8.69092V7.00586C0 6.83431 0.0608724 6.68766 0.182617 6.56592C0.304362 6.44417 0.451009 6.3833 0.622559 6.3833C0.799642 6.3833 0.949056 6.44417 1.0708 6.56592C1.19255 6.68766 1.25342 6.83431 1.25342 7.00586V8.64111C1.25342 9.58187 1.4471 10.4064 1.83447 11.1147C2.22184 11.8231 2.76693 12.3737 3.46973 12.7666C4.17253 13.154 4.99707 13.3477 5.94336 13.3477C6.88965 13.3477 7.71143 13.154 8.40869 12.7666C9.11149 12.3737 9.65658 11.8231 10.0439 11.1147C10.4313 10.4064 10.625 9.58187 10.625 8.64111V7.00586C10.625 6.83431 10.6859 6.68766 10.8076 6.56592C10.9294 6.44417 11.0788 6.3833 11.2559 6.3833C11.4274 6.3833 11.5741 6.44417 11.6958 6.56592C11.8175 6.68766 11.8784 6.83431 11.8784 7.00586V8.69092C11.8784 9.77555 11.6543 10.7384 11.2061 11.5796C10.7633 12.4207 10.1436 13.0959 9.34668 13.605C8.5498 14.1086 7.62288 14.4046 6.56592 14.4932V16.4272H9.64551C9.82259 16.4272 9.97201 16.4881 10.0938 16.6099C10.2155 16.7316 10.2764 16.881 10.2764 17.0581C10.2764 17.2297 10.2155 17.3763 10.0938 17.498C9.97201 17.6198 9.82259 17.6807 9.64551 17.6807H2.23291C2.05583 17.6807 1.90641 17.6198 1.78467 17.498C1.66292 17.3763 1.60205 17.2297 1.60205 17.0581C1.60205 16.881 1.66292 16.7316 1.78467 16.6099C1.90641 16.4881 2.05583 16.4272 2.23291 16.4272H5.3125V14.4932C4.25553 14.4046 3.32861 14.1086 2.53174 13.605C1.73486 13.0959 1.1123 12.4207 0.664062 11.5796C0.221354 10.7384 0 9.77555 0 8.69092ZM5.94336 11.563C5.38997 11.563 4.90576 11.4357 4.49072 11.1812C4.07568 10.9266 3.75195 10.5752 3.51953 10.127C3.28711 9.67318 3.1709 9.15023 3.1709 8.55811V3.00488C3.1709 2.41276 3.28711 1.89258 3.51953 1.44434C3.75195 0.99056 4.07568 0.636393 4.49072 0.381836C4.90576 0.127279 5.38997 0 5.94336 0C6.49121 0 6.97266 0.127279 7.3877 0.381836C7.80827 0.636393 8.132 0.99056 8.35889 1.44434C8.59131 1.89258 8.70752 2.41276 8.70752 3.00488V8.55811C8.70752 9.15023 8.59131 9.67318 8.35889 10.127C8.132 10.5752 7.80827 10.9266 7.3877 11.1812C6.97266 11.4357 6.49121 11.563 5.94336 11.563Z" fill="#999999"/>
              </svg>
            </div>
            {/* 【修改】输入框：添加回车键支持和加载状态 */}
            <input
              type="text"
              placeholder="What would you like to do?"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              className="ai-input"
              onKeyPress={(e) => {
                // 【新增】支持按 Enter 键发送消息
                if (e.key === 'Enter' && !isLoading) {
                  handleStart()
                }
              }}
              disabled={isLoading}  // 【新增】加载时禁用输入框
            />
            {/* 【修改】Start 按钮：添加加载状态显示 */}
            <button 
              onClick={handleStart} 
              className="btn-start"
              disabled={isLoading}  // 【新增】加载时禁用按钮，防止重复提交
            >
              {isLoading ? 'Processing...' : 'Start'}  {/* 【新增】加载时显示"Processing..." */}
            </button>
          </div>
        </div>

        {/* Recommendation Section */}
        <section className="recommendation-section">
          <h2 className="section-title">Recommendation</h2>
          <div className="recommendation-cards">
            <div className="recommendation-card">
              <div className="card-icon">
                <img src="/fly.jpg" alt="Flight" width="40" height="40" style={{ objectFit: 'contain' }} />
              </div>
              <div className="card-content">
                <h3 className="card-title">Book return fare ticket</h3>
                <p className="card-description">based on the onward air ticket you ordered</p>
              </div>
            </div>

            <div className="recommendation-card">
              <div className="card-icon avatar-icon">
                <img src="/resume.jpg" alt="Podcast" width="40" height="40" style={{ borderRadius: '50%', objectFit: 'cover' }} />
              </div>
              <div className="card-content">
                <h3 className="card-title">Listen to podcast of Wu</h3>
                <p className="card-description">based on your podcast play history and frequency</p>
              </div>
            </div>

            <div className="recommendation-card">
              <div className="card-icon">
                <img src="/shoe.jpg" alt="Shoes" width="40" height="40" style={{ objectFit: 'contain' }} />
              </div>
              <div className="card-content">
                <h3 className="card-title">Order winter new shoes</h3>
                <p className="card-description">based on your purchase history and season change</p>
              </div>
            </div>
          </div>
        </section>

        {/* Previous Tasks and Agents Section */}
        <div className="bottom-sections">
          {/* Previous Tasks */}
          <section className="previous-section">
            <h2 className="section-title">Previous Tasks</h2>
            <div className="task-list">
              <div className="task-item">
                <div className="task-icon">
                  <img src="/1766985723001.jpg" alt="Movie" width="48" height="48" style={{ objectFit: 'contain' }} />
                </div>
                <div className="task-content">
                  <h3 className="task-title">Watch Online streaming media</h3>
                  <p className="task-details">Zootopia, Avatar, Nezha, Frozen...</p>
                </div>
              </div>

              <div className="task-item">
                <div className="task-icon">
                  <img src="/1766985745558.jpg" alt="Hamburger" width="48" height="48" style={{ objectFit: 'contain' }} />
                </div>
                <div className="task-content">
                  <h3 className="task-title">Order dinner</h3>
                  <p className="task-details">Spicy diced chicken, egg fried rice...</p>
                </div>
              </div>

              <div className="task-item">
                <div className="task-icon">
                  <img src="/1766985752566.jpg" alt="Mighty Patch" width="48" height="48" style={{ objectFit: 'contain' }} />
                </div>
                <div className="task-content">
                  <h3 className="task-title">Buy a gift for your mom</h3>
                  <p className="task-details">Mighty Patch™ Original patch from Hero Cosmetics</p>
                </div>
              </div>
            </div>
          </section>

          {/* Previous Agents */}
          <section className="previous-section">
            <h2 className="section-title">Previous Agents</h2>
            <div className="agent-list">
              <div className="agent-item">
                <div className="agent-avatar">
                  <img src="/linan.png" alt="Li Nan" width="48" height="48" style={{ borderRadius: '50%', objectFit: 'cover' }} />
                </div>
                <div className="agent-content">
                  <h3 className="agent-title">Li Nan's music radio agent</h3>
                  <p className="agent-details">Love is Like a Tide, Toxic Perfume, Fairy Tale...</p>
                </div>
              </div>

              <div className="agent-item">
                <div className="agent-avatar">
                  <img src="/1766985761436.jpg" alt="Spring Airlines" width="48" height="48" style={{ borderRadius: '8px', objectFit: 'cover', backgroundColor: '#4caf50' }} />
                </div>
                <div className="agent-content">
                  <h3 className="agent-title">Spring Airlines</h3>
                  <p className="agent-details">20% discount flight from Shenzhen to Shanghai</p>
                </div>
              </div>

              <div className="agent-item">
                <div className="agent-avatar">
                  <img src="/1766985757167.jpg" alt="AIGC Avatar" width="48" height="48" style={{ borderRadius: '50%', objectFit: 'cover' }} />
                </div>
                <div className="agent-content">
                  <h3 className="agent-title">AIGC digital avatar agent</h3>
                  <p className="agent-details">Ads generation, Voice actor, Film stunt doubl...</p>
                </div>
              </div>
            </div>
          </section>
        </div>
      </main>
    </div>
  )
}

export default HomePage
