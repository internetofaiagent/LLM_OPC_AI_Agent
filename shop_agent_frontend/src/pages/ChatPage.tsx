import { useState, useEffect } from 'react'
import './ChatPage.css'

interface ChatPageProps {
  onBack: () => void
}

const ChatPage = ({ onBack }: ChatPageProps) => {
  const [inputValue, setInputValue] = useState('')
  const [showProductRecommendation, setShowProductRecommendation] = useState(false)
  const [showOrderConfirm, setShowOrderConfirm] = useState(false)
  const [showPaymentConfirm, setShowPaymentConfirm] = useState(false)
  const [showOrderSuccess, setShowOrderSuccess] = useState(false)
  const [showOrderTracking, setShowOrderTracking] = useState(false)

  useEffect(() => {
    const timer = setTimeout(() => {
      setShowProductRecommendation(true)
    }, 5000)

    return () => clearTimeout(timer)
  }, [])

  useEffect(() => {
    if (showPaymentConfirm) {
      const timer = setTimeout(() => {
        setShowOrderSuccess(true)
      }, 5000)

      return () => clearTimeout(timer)
    }
  }, [showPaymentConfirm])

  const handleStop = () => {
    // Stop logic here
  }

  const handleNewChat = () => {
    // New chat logic here
  }

  const handleOtherChoices = () => {
    // Other choices logic here
  }

  const handleViewDetail = () => {
    // View detail logic here
  }

  const handleOrder = () => {
    setShowOrderConfirm(true)
  }

  const handleBackToProduct = () => {
    setShowOrderConfirm(false)
  }

  const handleAddToCart = () => {
    // Add to cart logic here
  }

  const handleConfirmAndPay = () => {
    setShowPaymentConfirm(true)
  }

  const handleBackToOrder = () => {
    setShowPaymentConfirm(false)
  }

  const handleViewOrder = () => {
    setShowOrderTracking(true)
  }

  const handleBackToChat = () => {
    setShowOrderTracking(false)
  }

  return (
    <div className="chatpage-container">
      {/* Header Navigation */}
      <header className="header">
        <button onClick={onBack} className="back-button-header">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 15L7 10L12 5" stroke="#000" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </button>
        <nav className="nav">
          <a href="#" className={`nav-link ${!showOrderTracking ? 'active' : ''}`}>Home</a>
          <a href="#" className="nav-link">Agents</a>
          <a href="#" className={`nav-link ${showOrderTracking ? 'active' : ''}`}>Order</a>
          <a href="#" className="nav-link">OPC</a>
        </nav>
        <div className="user-profile">
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="16" cy="12" r="6" stroke="#666" strokeWidth="2" fill="none"/>
            <path d="M4 28c0-6.627 5.373-12 12-12s12 5.373 12 12" stroke="#666" strokeWidth="2" strokeLinecap="round"/>
          </svg>
        </div>
      </header>

      {/* Chat Content */}
      <main className="chat-content">
        {showOrderTracking ? (
          <div className="order-tracking-page">
            <div className="order-tracking-section">
              <h2 className="order-tracking-section-title">Ordered and Paid</h2>
              <div className="order-tracking-card">
                <div className="order-tracking-product">
                  <div className="order-tracking-product-image">
                    <img src="/1767011307409.jpg" alt="Christmas Tree" />
                  </div>
                  <div className="order-tracking-product-info">
                    <h3 className="order-tracking-product-title">Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor w/Dense Branches, Easy Assembly, Metal Base</h3>
                    <div className="order-tracking-product-details">
                      <div className="order-tracking-detail-item">
                        <span>Item amount:</span>
                        <span>$79.99</span>
                      </div>
                      <div className="order-tracking-detail-item">
                        <span>Total amount:</span>
                        <span>$80.8</span>
                      </div>
                      <div className="order-tracking-detail-item">
                        <span>Quantity:</span>
                        <span>1</span>
                      </div>
                      <div className="order-tracking-detail-item">
                        <span>Shipping address:</span>
                        <span>Room 104, Anju Garden</span>
                      </div>
                      <div className="order-tracking-detail-item">
                        <span>Contact:</span>
                        <span>15602901221</span>
                      </div>
                    </div>
                    <div className="order-tracking-actions">
                      <button className="btn-order-cancel">Cancel</button>
                      <button className="btn-order-contact">Contact</button>
                    </div>
                  </div>
                </div>
                <div className="order-tracking-timeline">
                  <div className="timeline-agent completed">
                    <div className="timeline-agent-icon">
                      <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="16" cy="16" r="14" fill="#0066cc"/>
                        <circle cx="16" cy="12" r="4" fill="#ffffff"/>
                        <path d="M8 26c0-4.418 3.582-8 8-8s8 3.582 8 8" stroke="#ffffff" strokeWidth="2" strokeLinecap="round"/>
                      </svg>
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">You</div>
                      <div className="timeline-agent-status">created order and paid on 20 Dec</div>
                    </div>
                  </div>
                  <div className="timeline-connector completed"></div>
                  <div className="timeline-agent completed">
                    <div className="timeline-agent-icon">
                      <img src="/1767092525632.jpg" alt="Alipay" className="timeline-agent-logo" />
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">Alipay</div>
                      <div className="timeline-agent-status">received payment and created hashed time lock contract on 20 Dec</div>
                    </div>
                  </div>
                  <div className="timeline-connector"></div>
                  <div className="timeline-agent">
                    <div className="timeline-agent-icon">
                      <img src="/1767011321984.jpg" alt="Holiday Essence" className="timeline-agent-logo" />
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">Holiday Essence</div>
                      <div className="timeline-agent-status">will send the item to logistic agent on 20 Dec</div>
                    </div>
                  </div>
                  <div className="timeline-connector"></div>
                  <div className="timeline-agent">
                    <div className="timeline-agent-icon">
                      <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <rect width="32" height="32" rx="4" fill="#ff6600"/>
                        <text x="16" y="20" textAnchor="middle" fill="#ffffff" fontSize="16" fontWeight="bold">SF</text>
                      </svg>
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">Shunfeng Express</div>
                      <div className="timeline-agent-status">will receive and deliver the item on 23 Dec</div>
                    </div>
                  </div>
                  <div className="timeline-connector"></div>
                  <div className="timeline-agent">
                    <div className="timeline-agent-icon-group">
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                        <path d="M2 17L12 22L22 17" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                        <path d="M2 12L12 17L22 12" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="8" cy="8" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                        <circle cx="16" cy="8" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                        <circle cx="12" cy="16" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                        <path d="M8 10L12 14M12 14L16 10" stroke="#666" strokeWidth="1.5" strokeLinecap="round"/>
                      </svg>
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">Shenzhen Notary and E-commerce DAO</div>
                      <div className="timeline-agent-status">will involve and judge if any disputes happen</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="order-tracking-section">
              <h2 className="order-tracking-section-title">Delivered</h2>
              <div className="order-tracking-card">
                <div className="order-tracking-product">
                  <div className="order-tracking-product-image">
                    <img src="/1766985723001.jpg" alt="Lexar Card" />
                  </div>
                  <div className="order-tracking-product-info">
                    <h3 className="order-tracking-product-title">Lexar LCXEXP4512G-RNENG Professional Gold Cfexpress 512gb 4.0 Type B Card</h3>
                    <div className="order-tracking-product-details">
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
                      <div className="order-tracking-detail-item">
                        <span>Shipping address:</span>
                        <span>Room 104, Anju Garden</span>
                      </div>
                      <div className="order-tracking-detail-item">
                        <span>Contact:</span>
                        <span>15602901221</span>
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
                  <div className="timeline-agent completed">
                    <div className="timeline-agent-icon">
                      <img src="/1767011321984.jpg" alt="Holiday Essence" className="timeline-agent-logo" />
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">Holiday Essence</div>
                      <div className="timeline-agent-status">sent the item to logistic agent on 8 Dec</div>
                    </div>
                  </div>
                  <div className="timeline-connector completed"></div>
                  <div className="timeline-agent completed">
                    <div className="timeline-agent-icon">
                      <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <rect width="32" height="32" rx="4" fill="#ff6600"/>
                        <text x="16" y="20" textAnchor="middle" fill="#ffffff" fontSize="16" fontWeight="bold">SF</text>
                      </svg>
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">Shunfeng Express</div>
                      <div className="timeline-agent-status">received and delivered the item on 10 Dec</div>
                    </div>
                  </div>
                  <div className="timeline-connector"></div>
                  <div className="timeline-agent">
                    <div className="timeline-agent-icon">
                      <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="16" cy="16" r="14" fill="#0066cc"/>
                        <circle cx="16" cy="12" r="4" fill="#ffffff"/>
                        <path d="M8 26c0-4.418 3.582-8 8-8s8 3.582 8 8" stroke="#ffffff" strokeWidth="2" strokeLinecap="round"/>
                      </svg>
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">You</div>
                      <div className="timeline-agent-status">need to confirm the order</div>
                    </div>
                  </div>
                  <div className="timeline-connector"></div>
                  <div className="timeline-agent">
                    <div className="timeline-agent-icon">
                      <img src="/1767092525632.jpg" alt="Alipay" className="timeline-agent-logo" />
                    </div>
                    <div className="timeline-agent-info">
                      <div className="timeline-agent-name">Alipay</div>
                      <div className="timeline-agent-status">will unlock the contract and send your payment to seller</div>
                    </div>
                  </div>
                  <div className="timeline-connector"></div>
                  <div className="timeline-agent">
                    <div className="timeline-agent-icon-group">
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                        <path d="M2 17L12 22L22 17" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                        <path d="M2 12L12 17L22 12" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="8" cy="8" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                        <circle cx="16" cy="8" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                        <circle cx="12" cy="16" r="2" stroke="#666" strokeWidth="1.5" fill="none"/>
                        <path d="M8 10L12 14M12 14L16 10" stroke="#666" strokeWidth="1.5" strokeLinecap="round"/>
                      </svg>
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
        ) : (
        <div className="chat-messages">
          <div className="message user-message">
            <div className="message-bubble user-bubble">
              What can I give to my friend John as Christmas gift?
            </div>
          </div>

          <div className="message assistant-message">
              {showOrderSuccess ? (
              <div className="order-success-card">
                <div className="order-success-header">
                  <div className="order-success-title-row">
                    <h2 className="order-success-title">Well done! You have bought the item and created the order.</h2>
                    <div className="order-success-checkmark">
                      <svg width="48" height="48" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="24" cy="24" r="24" fill="#4caf50"/>
                        <path d="M16 24L22 30L32 18" stroke="#ffffff" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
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
                      <div className="order-success-details">
                        <div className="order-success-detail-row">
                          <span>Item amount:</span>
                          <span className="order-success-detail-value">$79.99</span>
                        </div>
                        <div className="order-success-detail-row">
                          <span>Total amount:</span>
                          <span className="order-success-detail-value">$80.8</span>
                        </div>
                        <div className="order-success-detail-row">
                          <span>Shipping address:</span>
                          <span>Room 104, Anju Garden</span>
                        </div>
                        <div className="order-success-detail-row">
                          <span>Contact:</span>
                          <span>15602901221</span>
                        </div>
                        <div className="order-success-detail-row">
                          <span>Estimated arrival time:</span>
                          <span>3pm~5pm, 22 Dec 2025</span>
                        </div>
                      </div>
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
                      <div className="payment-amount-large">144.54</div>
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
                      <div className="payment-sidebar-amount">144.54元</div>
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
                            <div className="order-product-price">$79.99</div>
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
                                  <div>Holiday Essence</div>
                                  <div>seller agent</div>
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
                            <div><span className="spec-label">Size:</span> 6"D x 29"W x 48"H</div>
                            <div><span className="spec-label">Material:</span> Polyvinyl Chloride</div>
                            <div><span className="spec-label">Weight:</span> 1.59 Kilograms</div>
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
                          <span className="order-amount-value">$80.8</span>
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
                    <button onClick={handleAddToCart} className="btn-order-cart">
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M3 3H5L5.4 5M7 13H17L21 5H5.4M7 13L5.4 5M7 13L4.7 15.3C4.3 15.7 4.6 16.5 5.1 16.5H17M17 13V17C17 18.1 17.9 19 19 19C20.1 19 21 18.1 21 17V13M9 19.5C9.8 19.5 10.5 20.2 10.5 21C10.5 21.8 9.8 22.5 9 22.5C8.2 22.5 7.5 21.8 7.5 21C7.5 20.2 8.2 19.5 9 19.5ZM20 19.5C20.8 19.5 21.5 20.2 21.5 21C21.5 21.8 20.8 22.5 20 22.5C19.2 22.5 18.5 21.8 18.5 21C18.5 20.2 19.2 19.5 20 19.5Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                      Add to Cart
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
                  <div className="product-image">
                    <img src="/1767011307409.jpg" alt="Christmas Tree" style={{ width: '100%', height: '100%', objectFit: 'cover', borderRadius: '8px' }} />
                  </div>
                  <div className="product-details">
                    <h3 className="product-title">Christmas Tree, 4.5ft Premium Unlit Realistic Spruce Holiday Décor w/Dense Branches, Easy Assembly, Metal Base</h3>
                    <div className="product-header-row">
                      <div className="product-header-left">
                        <div className="product-price">$79.99</div>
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
                        <div className="seller-logo-circle">
                          <img src="/1767011321984.jpg" alt="Holiday Essence" width="32" height="32" style={{ borderRadius: '50%', objectFit: 'cover' }} />
                        </div>
                        <div className="seller-text">Holiday Essence seller agent</div>
                      </div>
                    </div>
                    <div className="product-info-row">
                      <div className="shipping-info">
                        <div>Free delivery</div>
                        <div>3 days shipping time</div>
                        <div>7-day free return</div>
                      </div>
                      <div className="product-specs">
                        <div>Size: 6"D x 29"W x 48"H</div>
                        <div>Material: Polyvinyl Chloride</div>
                        <div>Weight: 1.59 Kilograms</div>
                      </div>
                    </div>
                    <div className="product-actions">
                      <button onClick={handleOtherChoices} className="btn-other">Other Choices</button>
                      <button onClick={handleViewDetail} className="btn-view">View Detail</button>
                      <button onClick={handleOrder} className="btn-order">Order &gt;</button>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
        )}
      </main>

      {/* Footer Input Bar */}
      <footer className="chat-footer">
        {showOrderTracking ? (
          <>
            <div className="footer-left">History</div>
            <div className="footer-center">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" className="footer-mic">
                <path d="M12 1C10.34 1 9 2.34 9 4V12C9 13.66 10.34 15 12 15C13.66 15 15 13.66 15 12V4C15 2.34 13.66 1 12 1Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                <path d="M19 10V12C19 16.42 15.42 20 11 20M11 20V24M11 20H7" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </div>
            <div className="footer-right">
              <button className="btn-start">Start</button>
              <button onClick={handleNewChat} className="btn-new">+ New</button>
            </div>
          </>
        ) : (
          <>
            <div className="footer-left">History</div>
            <div className="footer-center">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" className="footer-mic">
                <path d="M12 1C10.34 1 9 2.34 9 4V12C9 13.66 10.34 15 12 15C13.66 15 15 13.66 15 12V4C15 2.34 13.66 1 12 1Z" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                <path d="M19 10V12C19 16.42 15.42 20 11 20M11 20V24M11 20H7" stroke="#666" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
              <input
                type="text"
                placeholder=""
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                className="footer-input"
              />
            </div>
            <div className="footer-right">
              <button onClick={handleStop} className="btn-stop">Stop</button>
              <button onClick={handleNewChat} className="btn-new">+ New</button>
            </div>
          </>
        )}
      </footer>
    </div>
  )
}

export default ChatPage

