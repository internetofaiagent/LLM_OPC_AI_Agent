import { useState } from 'react'
import './SignUpPage.css'

interface SignUpPageProps {
  onBack: () => void
}

const SignUpPage = ({ onBack }: SignUpPageProps) => {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [phoneNumber, setPhoneNumber] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')

  // 【修改】注册功能 - 发送数据到后端
  const handleSignUp = async (e: React.FormEvent) => {
    e.preventDefault()
    
    // 检测必填项是否为空
    if (!username.trim()) {
      alert('Please enter your username')
      return
    }
    if (!email.trim()) {
      alert('Please enter your email address')
      return
    }
    if (!phoneNumber.trim()) {
      alert('Please enter your phone number')
      return
    }
    if (!password.trim()) {
      alert('Please enter your password')
      return
    }
    if (!confirmPassword.trim()) {
      alert('Please confirm your password again')
      return
    }
    // 检测两次密码是否一致
    if (password !== confirmPassword) {
      alert('Passwords do not match, please try again')
      return
    }

    try {
      const response = await fetch('/api/auth/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: username,
          email: email,
          phone_number: phoneNumber,
          password: password
        })
      })

      const data = await response.json()
      console.log('注册响应:', data)
      
      if (data.success) {
        alert('Sign up successful!')
        onBack()  // 返回登录页
      }
    } catch (error) {
      console.error('注册失败:', error)
      alert('Sign up failed, please check your network')
    }
  }

  return (
    <div className="signup-container">
      <div className="logo-container">
        <div className="logo">
          <img src="/logo.png" alt="AI Logo" width="60" height="60" />
        </div>
      </div>

      <div className="signup-card">
        <div className="card-header">
          <button onClick={onBack} className="back-button">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 15L7 10L12 5" stroke="black" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </button>
        </div>
        <h1 className="title">Sign Up</h1>

        <p className="description">
          Start to have your autonomous AI agent and direct agent connection in our P2P user agent network
        </p>

        <form onSubmit={handleSignUp} className="signup-form">
          <div className="input-section">
            <label className="section-label">Text Field(s)</label>
            <div className="input-group-container">
              <div className="input-group">
                <input
                  type="text"
                  placeholder="Username:"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="input-field"
                />
              </div>

              <div className="input-group">
                <input
                  type="email"
                  placeholder="Email Address:"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="input-field"
                />
              </div>

              <div className="input-group">
                <input
                  type="tel"
                  placeholder="Phone Number:"
                  value={phoneNumber}
                  onChange={(e) => setPhoneNumber(e.target.value)}
                  className="input-field"
                />
              </div>

              <div className="input-group">
                <input
                  type="password"
                  placeholder="Password:"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="input-field"
                />
              </div>

              <div className="input-group">
                <input
                  type="password"
                  placeholder="Confirm Password:"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  className="input-field"
                />
              </div>
            </div>
          </div>

          <button type="submit" className="btn-signup-primary">
            Sign Up
          </button>

          <button type="button" onClick={onBack} className="btn-signup-secondary">
            Login
          </button>
        </form>
      </div>
    </div>
  )
}

export default SignUpPage

