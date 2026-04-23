import React, { useState } from 'react';
import './AgentsPage.css';

interface AgentsPageProps {
  onNavigateToHome?: () => void;
  onNavigateToUserConfig?: () => void;
  onNavigateToOpc?: () => void;
  onNavigateToOrders?: () => void;
  onStartChat?: (message: string) => void;
}

const AgentsPage: React.FC<AgentsPageProps> = ({ onNavigateToHome, onNavigateToUserConfig, onNavigateToOpc, onNavigateToOrders, onStartChat }) => {
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleHistory = () => {
    console.log('History clicked');
  };

  const handleStart = async () => {
    if (!inputValue.trim()) {
      alert('Please input your request.');
      return;
    }

    try {
      setIsLoading(true);

      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: inputValue,
          user_id: 'default_user',
          session_id: null,
          timestamp: new Date().toISOString()
        })
      });

      if (!response.ok) {
        throw new Error(`请求失败: ${response.status}`);
      }

      const data = await response.json();

      if (data.success) {
        if (onStartChat) {
          onStartChat(inputValue);
        }
        setInputValue('');
      } else {
        alert(data.error || '处理失败，请稍后重试');
      }
    } catch (error) {
      console.error('发送消息失败:', error);
      alert('发送失败，请检查网络连接或稍后重试');
    } finally {
      setIsLoading(false);
    }
  };

  const handleNew = () => {
    console.log('New clicked');
    setInputValue('');
  };

  return (
    <div className="agents-page-container">
      {/* 顶部导航栏 - 与 HomePage 样式一致 */}
      <header className="agents-header">
        <div className="header-left-placeholder"></div>
        <nav className="agents-nav">
          <button onClick={onNavigateToHome}>Home</button>
          <button className="active">Agents</button>
          <button onClick={onNavigateToOrders}>Order</button>
          <button onClick={onNavigateToOpc}>OPC</button>
        </nav>
        <div className="agents-user-profile" onClick={onNavigateToUserConfig}>
          <img src="/user.png" alt="User" width="35" height="35" style={{ objectFit: 'contain' }} />
        </div>
      </header>

      {/* 主要内容区域 */}
      <main className="agents-main-content">
        <div className="agents-main-inner">
        {/* E-commerce Agents 区域 */}
        <section className="agents-section">
          <h2 className="agents-section-title">E-commerce Agents <span className="arrow">›</span></h2>
          <div className="opc-grid">
            {/* Agent 1 */}
            <div className="agent-card">
              <div className="agent-header">
                <div className="agent-logo">
                  <img src="/melaxin.png" alt="Dr.Melaxin" width="180" height="180" />
                  <div className="agent-logo-text">Dr.Melaxin</div>
                </div>
                <p className="agent-description">
                  Flash Sale Alert! <br />
                  Our best-selling is 30% off for the next 24 hours!
                </p>
              </div>
              <div className="agent-products">
                <div className="product-item">
                  <img src="/cat.png" alt="Product" />
                  <div className="product-info">
                    <h4>Cat Clothes Heattech</h4>
                    <div className="product-price">
                      <span className="price-current">$79.99</span>
                      <span className="price-original">$86.99</span>
                      <span className="price-discount">↓10%</span>
                    </div>
                    <p className="product-note">Bargain with the buyer for discount</p>
                  </div>
                </div>
                <div className="product-item">
                  <img src="/fashion.png" alt="Product" />
                  <div className="product-info">
                    <h4>Fashion Necklace ...</h4>
                    <div className="product-price">
                      <span className="price-current">$79.99</span>
                      <span className="price-original">$86.99</span>
                      <span className="price-discount">↓10%</span>
                    </div>
                    <p className="product-note">Join group purchase with deposit</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Agent 2 */}
            <div className="agent-card">
              <div className="agent-header">
                <div className="agent-logo">
                  <img src="/turbotax.png" alt="INTUIT" width="180" height="180"/>
                  <div className="agent-logo-text">TurboTax</div>
                </div>
                <p className="agent-description">Introducing the all-new product designed to boost your productivity</p>
              </div>
              <div className="agent-products">
                <div className="product-item">
                  <img src="/phone.png" alt="Product" />
                  <div className="product-info">
                    <h4>Cat Clothes Heattech</h4>
                    <div className="product-price">
                      <span className="price-current">$79.99</span>
                      <span className="price-original">$86.99</span>
                      <span className="price-discount">↓10%</span>
                    </div>
                    <p className="product-note">From multiple buyers</p>
                  </div>
                </div>
                <div className="product-item">
                  <img src="/doll.png" alt="Product" />
                  <div className="product-info">
                    <h4>Doll Outfits Costume</h4>
                    <div className="product-price">
                      <span className="price-current">$79.99</span>
                      <span className="price-original">$86.99</span>
                      <span className="price-discount">↓10%</span>
                    </div>
                    <p className="product-note">Negotiate for refurnished item</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Agent 3 */}
            <div className="agent-card">
              <div className="agent-header">
                <div className="agent-logo">
                  <img src="/medicube.png" alt="medicube" width="300" height="300"/>
                  <div className="agent-logo-text">medicube</div>
                </div>
                <p className="agent-description">🌿 Sustainable & Stylish! Our product is made from 100% eco-friendly materials</p>
              </div>
              <div className="agent-products">
                <div className="product-item">
                  <img src="/fashion.png" alt="Product" />
                  <div className="product-info">
                    <h4>Fashion Necklace ...</h4>
                    <div className="product-price">
                      <span className="price-current">$79.99</span>
                      <span className="price-original">$86.99</span>
                      <span className="price-discount">↓10%</span>
                    </div>
                    <p className="product-note">Join group purchase with deposit</p>
                  </div>
                </div>
                <div className="product-item">
                  <img src="/phone.png" alt="Product" />
                  <div className="product-info">
                    <h4>Cat Clothes Heattech</h4>
                    <div className="product-price">
                      <span className="price-current">$79.99</span>
                      <span className="price-original">$86.99</span>
                      <span className="price-discount">↓10%</span>
                    </div>
                    <p className="product-note">From multiple buyers</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* OPC Agents 区域 */}
        <section className="agents-section">
          <h2 className="agents-section-title">OPC Agents <span className="arrow">›</span></h2>
          <div className="agents-grid">
            {/* OPC Agent 1 */}
            <div className="opc-card">
              <div className="opc-user-review">
                <div className="opc-avatar-container">
                  <div className="opc-avatar">
                    <img src="/amy.png" alt="Amy" />
                  </div>
                  <strong className="opc-name">Amy</strong>
                </div>
                <div className="opc-user-info">
                  <p>Shoutout to @Brand for their amazing product. It completely transformed my Skin and Hair!</p>
                </div>
              </div>
              <div className="opc-service-item">
                <div className="opc-icon">
                  <svg width="35" height="35" viewBox="0 0 35 35" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M26.2501 26.2498C29.4717 26.2498 32.0834 21.0265 32.0834 14.5832C32.0834 8.13985 29.4717 2.9165 26.2501 2.9165C23.0284 2.9165 20.4167 8.13985 20.4167 14.5832C20.4167 21.0265 23.0284 26.2498 26.2501 26.2498Z" stroke="#EF681A" stroke-width="1.5"/>
                    <path d="M26.2501 2.9165C21.7249 2.9165 12.3449 6.38442 6.95779 8.53692C4.49029 9.52275 2.91675 11.9261 2.91675 14.5832C2.91675 17.2403 4.49175 19.6436 6.95779 20.6294C12.3449 22.7819 21.7249 26.2498 26.2501 26.2498" stroke="#EF681A" stroke-width="1.5"/>
                    <path d="M16.0417 32.0833L13.2082 30.5229C11.6954 29.6857 10.4684 28.4143 9.68539 26.8727C8.90241 25.3312 8.59948 23.5904 8.8157 21.875" stroke="#EF681A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </div>
                <div className="opc-service-info">
                  <h4>10k+ Followers for Advertising</h4>
                  <div className="opc-meta">
                    <span className="rating">4.5</span>
                    <span className="orders">10k+ order</span>
                    <span className="price">From $20</span>
                  </div>
                </div>
              </div>
              <div className="opc-service-item">
                <div className="opc-icon">
                    <svg width="37" height="37" viewBox="0 0 37 37" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path fill-rule="evenodd" clip-rule="evenodd" d="M18.5 32.375C20.3221 32.375 22.1263 32.0161 23.8097 31.3188C25.4931 30.6215 27.0227 29.5995 28.3111 28.3111C29.5995 27.0227 30.6215 25.4931 31.3188 23.8097C32.0161 22.1263 32.375 20.3221 32.375 18.5C32.375 16.6779 32.0161 14.8737 31.3188 13.1903C30.6215 11.5069 29.5995 9.97731 28.3111 8.68889C27.0227 7.40048 25.4931 6.37846 23.8097 5.68117C22.1263 4.98389 20.3221 4.625 18.5 4.625C14.8201 4.625 11.291 6.08683 8.68889 8.68889C6.08683 11.291 4.625 14.8201 4.625 18.5C4.625 22.1799 6.08683 25.709 8.68889 28.3111C11.291 30.9132 14.8201 32.375 18.5 32.375ZM16.6238 12.3179L25.325 17.1526C25.5652 17.2861 25.7653 17.4815 25.9047 17.7184C26.044 17.9553 26.1175 18.2252 26.1175 18.5C26.1175 18.7748 26.044 19.0447 25.9047 19.2816C25.7653 19.5185 25.5652 19.7139 25.325 19.8474L16.6238 24.6821C16.3421 24.8387 16.0243 24.919 15.702 24.9149C15.3797 24.9109 15.064 24.8228 14.7862 24.6592C14.5085 24.4956 14.2783 24.2623 14.1184 23.9824C13.9586 23.7025 13.8747 23.3857 13.875 23.0633V13.9367C13.8747 13.6143 13.9586 13.2975 14.1184 13.0176C14.2783 12.7377 14.5085 12.5044 14.7862 12.3408C15.064 12.1772 15.3797 12.0891 15.702 12.0851C16.0243 12.081 16.3421 12.1613 16.6238 12.3179Z" fill="#EF1717"/>
                    </svg>
                </div>
                <div className="opc-service-info">
                  <h4>Brand Promotion Ads Editing</h4>
                  <div className="opc-meta">
                    <span className="rating">4.5</span>
                    <span className="orders">10k+ order</span>
                    <span className="price">From $20</span>
                  </div>
                </div>
              </div>
            </div>

            {/* OPC Agent 2 */}
            <div className="opc-card">
              <div className="opc-user-review">
                <div className="opc-avatar-container">
                  <div className="opc-avatar">
                    <img src="/tom.png" alt="Tom" />
                  </div>
                  <strong className="opc-name">Tom</strong>
                </div>
                <div className="opc-user-info">
                  <p>Unboxing joy! My order arrived and it's even better in person. The quality is chef's kiss.</p>
                </div>
              </div>
              <div className="opc-service-item">
                <div className="opc-icon">
                    <svg width="35" height="35" viewBox="0 0 35 35" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M10.2083 11.6668L4.375 17.5002L10.2083 23.3335M24.7917 11.6668L30.625 17.5002L24.7917 23.3335M20.4167 5.8335L14.5833 29.1668" stroke="#1C60DE" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </div>
                <div className="opc-service-info">
                  <h4>Debug for LLM Training</h4>
                  <div className="opc-meta">
                    <span className="rating">4.5</span>
                    <span className="orders">10k+ order</span>
                    <span className="price">From $20</span>
                  </div>
                </div>
              </div>
              <div className="opc-service-item">
                <div className="opc-icon">
                    <svg width="35" height="35" viewBox="0 0 35 35" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M27.2417 32.0835H7.75838C7.15489 32.0826 6.56264 31.9201 6.04314 31.613C5.52364 31.3059 5.09583 30.8653 4.80414 30.337C4.51245 29.8086 4.36751 29.2119 4.38438 28.6086C4.40124 28.0054 4.5793 27.4176 4.90005 26.9064L6.22713 24.7918L13.1251 13.796V4.37516H10.2084V1.4585H24.7917V4.37516H21.875V13.796L28.773 24.7918L30.1 26.9064C30.4208 27.4176 30.5989 28.0054 30.6157 28.6086C30.6326 29.2119 30.4876 29.8086 30.196 30.337C29.9043 30.8653 29.4765 31.3059 28.957 31.613C28.4375 31.9201 27.8452 32.0826 27.2417 32.0835Z" fill="#40C41F"/>
                    </svg>
                </div>
                <div className="opc-service-info">
                  <h4>Automate Sci Experiments</h4>
                  <div className="opc-meta">
                    <span className="rating">4.5</span>
                    <span className="orders">10k+ order</span>
                    <span className="price">From $20</span>
                  </div>
                </div>
              </div>
            </div>

            {/* OPC Agent 3 */}
            <div className="opc-card">
              <div className="opc-user-review">
                <div className="opc-avatar-container">
                  <div className="opc-avatar">
                    <img src="/john.png" alt="John" />
                  </div>
                  <strong className="opc-name">John</strong>
                </div>
                <div className="opc-user-info">
                  <p>Honest review time! I can confirm: it's LEGIT. Thumbs up from me!</p>
                </div>
              </div>
              <div className="opc-service-item">
                <div className="opc-icon">
                    <svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M25.4999 6C27.1589 6 28.4324 7.2645 29.3759 8.625L29.6954 9.1065L29.9879 9.5865C30.0809 9.7435 30.1699 9.8975 30.2549 10.0485C31.4354 12.159 32.4629 14.9145 33.1424 17.637C33.8174 20.3385 34.1909 23.16 33.9524 25.3785C33.7124 27.606 32.5649 30 29.9999 30C27.6989 30 25.8854 28.77 24.4124 27.5685L22.7474 26.172C21.3629 25.038 19.8479 24 17.9999 24C16.1519 24 14.6354 25.038 13.2539 26.172L11.5889 27.567C10.1129 28.77 8.29944 30 5.99994 30C3.43344 30 2.28594 27.606 2.04744 25.3785C1.81044 23.1585 2.18244 20.3385 2.85744 17.637C3.53694 14.9145 4.56444 12.159 5.74494 10.0485L6.01194 9.585L6.30444 9.1065L6.62394 8.625C7.56744 7.2645 8.84094 6 10.4999 6C11.2649 6 12.0254 6.186 12.7724 6.405L13.6619 6.678C13.8089 6.723 13.9549 6.766 14.0999 6.807C15.3974 7.179 16.7249 7.5 17.9999 7.5C19.2749 7.5 20.6024 7.179 21.8999 6.807L23.2274 6.4065C23.9744 6.186 24.7349 6 25.4999 6ZM12.7499 12C11.7554 12 10.8016 12.3951 10.0983 13.0983C9.39503 13.8016 8.99994 14.7554 8.99994 15.75C8.99994 16.7446 9.39503 17.6984 10.0983 18.4017C10.8016 19.1049 11.7554 19.5 12.7499 19.5C13.7445 19.5 14.6983 19.1049 15.4016 18.4017C16.1049 17.6984 16.4999 16.7446 16.4999 15.75C16.4999 14.7554 16.1049 13.8016 15.4016 13.0983C14.6983 12.3951 13.7445 12 12.7499 12ZM23.2499 12C22.8521 12 22.4706 12.158 22.1893 12.4393C21.908 12.7206 21.7499 13.1022 21.7499 13.5V14.25H20.9999C20.6021 14.25 20.2206 14.408 19.9393 14.6893C19.658 14.9706 19.4999 15.3522 19.4999 15.75C19.4999 16.1478 19.658 16.5294 19.9393 16.8107C20.2206 17.092 20.6021 17.25 20.9999 17.25H21.7499V18C21.7499 18.3978 21.908 18.7794 22.1893 19.0607C22.4706 19.342 22.8521 19.5 23.2499 19.5C23.6478 19.5 24.0293 19.342 24.3106 19.0607C24.5919 18.7794 24.7499 18.3978 24.7499 18V17.25H25.4999C25.8978 17.25 26.2793 17.092 26.5606 16.8107C26.8419 16.5294 26.9999 16.1478 26.9999 15.75C26.9999 15.3522 26.8419 14.9706 26.5606 14.6893C26.2793 14.408 25.8978 14.25 25.4999 14.25H24.7499V13.5C24.7499 13.1022 24.5919 12.7206 24.3106 12.4393C24.0293 12.158 23.6478 12 23.2499 12ZM12.7499 15C12.9489 15 13.1396 15.079 13.2803 15.2197C13.4209 15.3603 13.4999 15.5511 13.4999 15.75C13.4999 15.9489 13.4209 16.1397 13.2803 16.2803C13.1396 16.421 12.9489 16.5 12.7499 16.5C12.551 16.5 12.3603 16.421 12.2196 16.2803C12.079 16.1397 11.9999 15.9489 11.9999 15.75C11.9999 15.5511 12.079 15.3603 12.2196 15.2197C12.3603 15.079 12.551 15 12.7499 15Z" fill="#CE1AF2"/>
                    </svg>
                </div>
                <div className="opc-service-info">
                  <h4>Gaming Scene Design</h4>
                  <div className="opc-meta">
                    <span className="rating">4.5</span>
                    <span className="orders">10k+ order</span>
                    <span className="price">From $20</span>
                  </div>
                </div>
              </div>
              <div className="opc-service-item">
                <div className="opc-icon">
                    <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M8.88857 30.3574H23.1114C25.884 30.3574 27.2634 28.9511 27.2634 26.1654V14.0048H17.5669C15.8526 14.0048 15.0491 13.1876 15.0491 11.4734V1.64307H8.88857C6.12972 1.64307 4.73657 3.06249 4.73657 5.84878V26.1654C4.73657 28.9642 6.12972 30.3574 8.88857 30.3574ZM17.6074 12.1699H27.116C27.0223 11.6208 26.6337 11.0848 26.0046 10.4288L18.6114 2.91564C17.9954 2.27278 17.4331 1.88421 16.8703 1.78992V11.4471C16.8703 11.9288 17.1251 12.1699 17.6074 12.1699Z" fill="#1993DF"/>
                    </svg>
                </div>
                <div className="opc-service-info">
                  <h4>Gaming Script Writing</h4>
                  <div className="opc-meta">
                    <span className="rating">4.5</span>
                    <span className="orders">10k+ order</span>
                    <span className="price">From $20</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>
        </div>
      </main>

      {/* 底部输入栏 - 与 ChatPage 一致 */}
      <footer className="agents-footer">
        <div className="footer-left">
          <button onClick={handleHistory} className="btn-history">History</button>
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
              if (e.key === 'Enter' && !isLoading) {
                handleStart();
              }
            }}
            disabled={isLoading}
          />
          <button onClick={handleStart} className="btn-start" disabled={isLoading}>
            {isLoading ? 'Processing...' : 'Start'}
          </button>
        </div>
        <div className="footer-right">
          <button onClick={handleNew} className="btn-new">+ New</button>
        </div>
      </footer>
    </div>
  );
};

export default AgentsPage;