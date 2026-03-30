import { useState } from 'react'
import './LoginPage.css'

interface LoginPageProps {
  onSignUp: () => void
  onLoginSuccess?: () => void
}

const LoginPage = ({ onSignUp, onLoginSuccess }: LoginPageProps) => {
  const [emailOrPhone, setEmailOrPhone] = useState('')
  const [password, setPassword] = useState('')

  // 【修改】检测是否为空，发送到后端
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    
    // 检测邮箱是否为空
    if (!emailOrPhone.trim()) {
      alert('Please enter your email or mobile phone number')
      return
    }
    
    // 检测密码是否为空
    if (!password) {
      alert('Please enter your password')
      return
    }

    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email_or_phone: emailOrPhone,
          password: password
        })
      })

      const data = await response.json()
      console.log('后端响应:', data)
      
      if (onLoginSuccess) {
        onLoginSuccess()
      }
    } catch (error) {
      console.error('发送失败:', error)
      alert('发送失败，请检查网络')
    }
  }

  return (
    <div className="login-container">
      <div className="logo-container">
        <div className="logo">
          <img src="/logo.png" alt="AI Logo" width="60" height="60" />
        </div>
      </div>

      <div className="login-card">
        <h1 className="title">
          Decentralized P2P<br />
          User Agent Network
        </h1>
        <p className="description">
          Your autonomous AI agent directly connecting and interacting with other user agents without centralized online platforms
        </p>

        <form onSubmit={handleLogin} className="login-form">
          <div className="input-group">
            <input
              type="text"
              placeholder="Email or Phone Number"
              value={emailOrPhone}
              onChange={(e) => setEmailOrPhone(e.target.value)}
              className="input-field"
            />
          </div>

          <div className="input-group">
            <input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="input-field"
            />
          </div>

          <button type="submit" className="btn-login">
            Login
          </button>

          <button type="button" onClick={onSignUp} className="btn-signup">
            Sign up
          </button>
        </form>
      </div>
    </div>
  )
}

export default LoginPage

