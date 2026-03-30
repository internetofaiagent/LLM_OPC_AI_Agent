import React, { useState } from 'react';
import './UserConfig.css';

interface UserConfigProps {
  onNavigateBack?: () => void;
  onNavigateToAgents?: () => void;
  onNavigateToOrders?: () => void;
  onNavigateToOpc?: () => void;
}

const UserConfig: React.FC<UserConfigProps> = ({ onNavigateBack, onNavigateToAgents, onNavigateToOrders, onNavigateToOpc }) => {
  const [activeMenuItem, setActiveMenuItem] = useState('Personal Data');
  const [showSecurityPrivacy, setShowSecurityPrivacy] = useState(false);
  const [showAccountManagement, setShowAccountManagement] = useState(false);

  const handleMenuItemClick = (itemName: string) => {
    setActiveMenuItem(itemName);
    if (itemName === 'Agent Security & Privacy') {
      setShowSecurityPrivacy(true);
      setShowAccountManagement(false);
    } else if (itemName === 'Account Management') {
      setShowAccountManagement(true);
      setShowSecurityPrivacy(false);
    } else {
      setShowSecurityPrivacy(false);
      setShowAccountManagement(false);
    }
  };

  return (
    <div className="user-config-container">
      {/* 顶部导航栏 - 与 HomePage 样式一致 */}
      <header className="top-navbar">
        <button className="back-button" onClick={onNavigateBack}>
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 15L7 10L12 5" stroke="#000" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </button>
        <nav className="nav-links">
          <button onClick={onNavigateBack}>Home</button>
          <button onClick={onNavigateToAgents}>Agents</button>
          <button onClick={onNavigateToOrders}>Order</button>
          <button onClick={onNavigateToOpc}>OPC</button>
        </nav>
        <div className="user-profile-config">
          <img src="/user-blue.png" alt="User" width="35" height="35" style={{ objectFit: 'contain' }} />
        </div>
      </header>

      <div className="content-wrapper">
        {/* 左侧配置菜单 */}
        <aside className="left-sidebar">
          <div className="sidebar-header">
            <h2>Agent Config</h2>
            <button className="expand-button">
              <svg width="24" height="20" viewBox="0 0 26 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M3.38672 19.7725C2.27441 19.7725 1.4305 19.4902 0.85498 18.9258C0.284993 18.3613 0 17.5257 0 16.4189V3.34521C0 2.24398 0.284993 1.41113 0.85498 0.84668C1.4305 0.282227 2.27441 0 3.38672 0H21.8809C22.9932 0 23.8343 0.284993 24.4043 0.85498C24.9798 1.41943 25.2676 2.24951 25.2676 3.34521V16.4189C25.2676 17.5202 24.9798 18.353 24.4043 18.9175C23.8343 19.4875 22.9932 19.7725 21.8809 19.7725H3.38672ZM3.49463 17.9463H21.7729C22.3042 17.9463 22.7109 17.8052 22.9932 17.5229C23.2809 17.2407 23.4248 16.8229 23.4248 16.2695V3.50293C23.4248 2.94401 23.2809 2.5262 22.9932 2.24951C22.7109 1.96729 22.3042 1.82617 21.7729 1.82617H3.49463C2.95231 1.82617 2.54004 1.96729 2.25781 2.24951C1.97559 2.5262 1.83447 2.94401 1.83447 3.50293V16.2695C1.83447 16.8229 1.97559 17.2407 2.25781 17.5229C2.54004 17.8052 2.95231 17.9463 3.49463 17.9463ZM8.35059 18.2534V1.47754H10.0938V18.2534H8.35059ZM6.25879 5.76904H3.93457C3.75749 5.76904 3.60807 5.70817 3.48633 5.58643C3.36458 5.45915 3.30371 5.31527 3.30371 5.15479C3.30371 4.98877 3.36458 4.84489 3.48633 4.72314C3.60807 4.6014 3.75749 4.54053 3.93457 4.54053H6.25879C6.43034 4.54053 6.57699 4.6014 6.69873 4.72314C6.82601 4.84489 6.88965 4.98877 6.88965 5.15479C6.88965 5.31527 6.82601 5.45915 6.69873 5.58643C6.57699 5.70817 6.43034 5.76904 6.25879 5.76904ZM6.25879 8.64111H3.93457C3.75749 8.64111 3.60807 8.58024 3.48633 8.4585C3.36458 8.33675 3.30371 8.19287 3.30371 8.02686C3.30371 7.86084 3.36458 7.71973 3.48633 7.60352C3.60807 7.48177 3.75749 7.4209 3.93457 7.4209H6.25879C6.43034 7.4209 6.57699 7.48177 6.69873 7.60352C6.82601 7.71973 6.88965 7.86084 6.88965 8.02686C6.88965 8.19287 6.82601 8.33675 6.69873 8.4585C6.57699 8.58024 6.43034 8.64111 6.25879 8.64111ZM6.25879 11.5215H3.93457C3.75749 11.5215 3.60807 11.4606 3.48633 11.3389C3.36458 11.2171 3.30371 11.0732 3.30371 10.9072C3.30371 10.7412 3.36458 10.6001 3.48633 10.4839C3.60807 10.3677 3.75749 10.3096 3.93457 10.3096H6.25879C6.43034 10.3096 6.57699 10.3677 6.69873 10.4839C6.82601 10.6001 6.88965 10.7412 6.88965 10.9072C6.88965 11.0732 6.82601 11.2171 6.69873 11.3389C6.57699 11.4606 6.43034 11.5215 6.25879 11.5215Z" fill="#333333"/>
              </svg>
            </button>
          </div>

          <div className="search-box">
            <input type="text" placeholder="Search" />
            <button className="voice-search">
              <svg width="12" height="18" viewBox="0 0 12 18" fill="none" xmlns="http://www.w3.org/2000/svg" className="icon-mic">
                <path d="M0 8.69092V7.00586C0 6.83431 0.0608724 6.68766 0.182617 6.56592C0.304362 6.44417 0.451009 6.3833 0.622559 6.3833C0.799642 6.3833 0.949056 6.44417 1.0708 6.56592C1.19255 6.68766 1.25342 6.83431 1.25342 7.00586V8.64111C1.25342 9.58187 1.4471 10.4064 1.83447 11.1147C2.22184 11.8231 2.76693 12.3737 3.46973 12.7666C4.17253 13.154 4.99707 13.3477 5.94336 13.3477C6.88965 13.3477 7.71143 13.154 8.40869 12.7666C9.11149 12.3737 9.65658 11.8231 10.0439 11.1147C10.4313 10.4064 10.625 9.58187 10.625 8.64111V7.00586C10.625 6.83431 10.6859 6.68766 10.8076 6.56592C10.9294 6.44417 11.0788 6.3833 11.2559 6.3833C11.4274 6.3833 11.5741 6.44417 11.6958 6.56592C11.8175 6.68766 11.8784 6.83431 11.8784 7.00586V8.69092C11.8784 9.77555 11.6543 10.7384 11.2061 11.5796C10.7633 12.4207 10.1436 13.0959 9.34668 13.605C8.5498 14.1086 7.62288 14.4046 6.56592 14.4932V16.4272H9.64551C9.82259 16.4272 9.97201 16.4881 10.0938 16.6099C10.2155 16.7316 10.2764 16.881 10.2764 17.0581C10.2764 17.2297 10.2155 17.3763 10.0938 17.498C9.97201 17.6198 9.82259 17.6807 9.64551 17.6807H2.23291C2.05583 17.6807 1.90641 17.6198 1.78467 17.498C1.66292 17.3763 1.60205 17.2297 1.60205 17.0581C1.60205 16.881 1.66292 16.7316 1.78467 16.6099C1.90641 16.4881 2.05583 16.4272 2.23291 16.4272H5.3125V14.4932C4.25553 14.4046 3.32861 14.1086 2.53174 13.605C1.73486 13.0959 1.1123 12.4207 0.664062 11.5796C0.221354 10.7384 0 9.77555 0 8.69092ZM5.94336 11.563C5.38997 11.563 4.90576 11.4357 4.49072 11.1812C4.07568 10.9266 3.75195 10.5752 3.51953 10.127C3.28711 9.67318 3.1709 9.15023 3.1709 8.55811V3.00488C3.1709 2.41276 3.28711 1.89258 3.51953 1.44434C3.75195 0.99056 4.07568 0.636393 4.49072 0.381836C4.90576 0.127279 5.38997 0 5.94336 0C6.49121 0 6.97266 0.127279 7.3877 0.381836C7.80827 0.636393 8.132 0.99056 8.35889 1.44434C8.59131 1.89258 8.70752 2.41276 8.70752 3.00488V8.55811C8.70752 9.15023 8.59131 9.67318 8.35889 10.127C8.132 10.5752 7.80827 10.9266 7.3877 11.1812C6.97266 11.4357 6.49121 11.563 5.94336 11.563Z" fill="#999999"/>
              </svg>
            </button>
          </div>

          <div className="menu-section">
            <h3 className="section-title">Account</h3>
            <button 
              className={`menu-item ${activeMenuItem === 'Personal Data' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Personal Data')}
            >
              Personal Data
            </button>
            <button 
              className={`menu-item ${activeMenuItem === 'Account Management' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Account Management')}
            >
              Account Management
            </button>
          </div>

          <div className="menu-section">
            <h3 className="section-title">My Agent</h3>
            <button 
              className={`menu-item ${activeMenuItem === 'Agent Management' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Agent Management')}
            >
              Agent Management
            </button>
            <button 
              className={`menu-item ${activeMenuItem === 'Authorization' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Authorization')}
            >
              Authorization
            </button>
            <button 
              className={`menu-item ${activeMenuItem === 'Agent Security & Privacy' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Agent Security & Privacy')}
            >
              Agent Security & Privacy
            </button>
          </div>

          <div className="menu-section">
            <h3 className="section-title">Third-party Agents</h3>
            <button 
              className={`menu-item ${activeMenuItem === 'Search & Connection' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Search & Connection')}
            >
              Search & Connection
            </button>
            <button 
              className={`menu-item ${activeMenuItem === 'Selection & Recommendation' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Selection & Recommendation')}
            >
              Selection & Recommendation
            </button>
            <button 
              className={`menu-item ${activeMenuItem === 'Collaboration Strategy' ? 'active' : ''}`}
              onClick={() => handleMenuItemClick('Collaboration Strategy')}
            >
              Collaboration Strategy
            </button>
          </div>
        </aside>

        {/* 右侧用户信息区域 */}
        <main className="user-config-main-content">
          {showSecurityPrivacy ? (
            <div className="security-privacy-content">
              <h2 className="card-title">Agent Security & Privacy</h2>
              
              

              <div className="privacy-list">
                <div className="privacy-header">
                  <p className="privacy-description">Only allowed to collect and store following data:</p>
                </div>
                
                <div className="privacy-section">
                  <div className="privacy-level-item">
                    <span className="privacy-level-title">Level 3 : Highly sensitive</span>
                    <div className="privacy-icons">
                      <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                        <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                      <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </div>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Financial information</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Location & trajectory</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Health information</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-section">
                  <div className="privacy-level-item">
                    <span className="privacy-level-title">Level 2: Moderate sensitive</span>
                    <div className="privacy-icons">
                      <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                        <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                      <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </div>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Social activities</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Hobbies & Preference</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Education</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Work</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-section">
                  <div className="privacy-level-item">
                    <span className="privacy-level-title">Level 1: Low sensitive</span>
                    <div className="privacy-icons">
                      <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                        <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                      <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </div>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Basic identification</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="privacy-item">
                  <span className="privacy-item-text">Social media posts</span>
                  <div className="privacy-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>
              </div>
            </div>
          ) : showAccountManagement ? (
            <div className="account-management-content">
              <h2 className="card-title">Account Management</h2>
              
              <div className="account-management-list">
                <div className="account-management-section">
                  <div className="account-management-level-item">
                    <span className="account-management-level-title">Data Authorization</span>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text"> Questionnaire auto filling</span>
                  <div className="account-management-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Real-time bargain</span>
                  <div className="account-management-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Personalized recommendations</span>
                  <div className="account-management-icons">
                    <svg className="check-icon" width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <circle cx="10" cy="10" r="10" fill="#4CAF50"/>
                      <path d="M6 10L9 13L14 7" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="account-management-section">
                  <div className="account-management-level-item">
                    <span className="account-management-level-title">Data storage</span>
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Location: C/Programs/MyAgent</span>
                  <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Manage</span>
                  <div className="account-management-buttons">
                    <button className="account-btn">Transfer</button>
                    <button className="account-btn">Backup</button>
                    <button className="account-btn delete-btn">Delete</button>
                  </div>
                </div>


                <div className="account-management-section">
                  <div className="account-management-level-item">
                    <span className="account-management-level-title">E-Commerce Settings</span>
                    <div className="account-management-icons">
                      <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </div>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Payment</span>
                  <div className="account-management-icons">
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Logistics</span>
                  <div className="account-management-icons">
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Arbitration</span>
                  <div className="account-management-icons">
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>

                <div className="account-management-item">
                  <span className="account-management-item-text">Bargain</span>
                  <div className="account-management-icons">
                    <svg className="arrow-icon" width="8" height="14" viewBox="0 0 8 14" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 1L7 7L1 13" stroke="#0066ff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <>
              <div className="content-header">
                <h1>Content Area</h1>
              </div>

              <h2 className="card-title">User Info</h2>

              <div className="user-info-card">
            <div className="user-info-content">
              <div className="user-avatar">
                <img src="/model.png" alt="User Avatar" />
                <div className="avatar-size">178 × 604</div>
              </div>

              <div className="user-details">
                <section className="info-section">
                  <h3 className="section-heading">Basics</h3>
                  <div className="info-item">
                    <span className="info-label">Name:</span>
                    <span className="info-value">Zhang Wei &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Age:</span>
                    <span className="info-value">32 &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Gender:</span>
                    <span className="info-value">Male &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Location:</span>
                    <span className="info-value">Hangzhou &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Education:</span>
                    <span className="info-value">Undergraduate &gt;</span>
                  </div>
                </section>

                <section className="info-section">
                  <h3 className="section-heading">Work & Finance</h3>
                  <div className="info-item">
                    <span className="info-label">Position:</span>
                    <span className="info-value">Senior Technical Specialist &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Industry:</span>
                    <span className="info-value">Information Technology &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Employer:</span>
                    <span className="info-value">XQOCITY META LIMITED &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Latest monthly income:</span>
                    <span className="info-value">$50000 &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Latest monthly expenditure:</span>
                    <span className="info-value">$30000 &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Current Balance:</span>
                    <span className="info-value">$243000 &gt;</span>
                  </div>
                </section>

                <section className="info-section">
                  <h3 className="section-heading">Social Relations</h3>
                  <div className="info-item">
                    <span className="info-label">Wife:</span>
                    <span className="info-value">Feng Li &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Son:</span>
                    <span className="info-value">Wang Wei &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Daughter:</span>
                    <span className="info-value">Teng Li &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Mom:</span>
                    <span className="info-value">Ceng Chen &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Dad:</span>
                    <span className="info-value">Qing Li &gt;</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Friend:</span>
                    <span className="info-value">Jacky &gt;, Emerson &gt;, Tommy &gt;</span>
                  </div>
                </section>

                <section className="info-section">
                  <h3 className="section-heading">Life & Play</h3>
                </section>
              </div>
            </div>
          </div>
            </>
          )}
        </main>
      </div>
    </div>
  );
};

export default UserConfig;