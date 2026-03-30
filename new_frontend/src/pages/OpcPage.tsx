import React, { useState, useRef, useEffect } from 'react';
import './OpcPage.css';

interface OpcPageProps {
  onNavigateToHome?: () => void;
  onNavigateToAgents?: () => void;
  onNavigateToUserConfig?: () => void;
  onNavigateToOrders?: () => void;
  onStartChat?: (message: string) => void;
  showBackButton?: boolean;
  onBackFromOpc?: () => void;
}

const OpcPage: React.FC<OpcPageProps> = ({ onNavigateToHome, onNavigateToAgents, onNavigateToUserConfig, onNavigateToOrders, onStartChat, showBackButton = false, onBackFromOpc }) => {
  const [inputValue, setInputValue] = useState('');
  const [showPlayIcon, setShowPlayIcon] = useState(false);
  const [showSurvey, setShowSurvey] = useState(false);
  const [activeSurveyItem, setActiveSurveyItem] = useState('');
  const [showQuestions, setShowQuestions] = useState(false);
  const [q1Answer, setQ1Answer] = useState('option3');
  const [q2Answers, setQ2Answers] = useState(['option2', 'option4', 'option5']);
  const [q3Answers, setQ3Answers] = useState(['option1', 'option2', 'option3', 'option5']);
  const [isLoading, setIsLoading] = useState(false);

  const questionRefs = useRef<{ [key: string]: HTMLDivElement | null }>({});
  const scrollContainerRef = useRef<HTMLDivElement | null>(null);

  const handleHistory = () => {
    console.log('History clicked');
  };

  const handleLogoClick = () => {
    setShowPlayIcon(!showPlayIcon);
  };

  const handleStart = async () => {
    if (!inputValue.trim()) {
      alert('请输入您的需求');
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

  const handleBackButton = () => {
    if (showSurvey && showQuestions) {
      // 如果在问卷问题页面，返回到问卷开始页面
      setShowQuestions(false);
      setActiveSurveyItem(''); // 清空active状态
    } else if (showSurvey && !showQuestions) {
      // 如果在问卷开始页面，返回到OPC主页面
      setShowSurvey(false);
    } else {
      // 如果在OPC主页面，返回到home
      onNavigateToHome?.();
    }
  };

  const handleSurveyItemClick = (itemName: string) => {
    setActiveSurveyItem(itemName);
    // 滚动到对应问题
    const questionElement = questionRefs.current[itemName];
    if (questionElement && scrollContainerRef.current) {
      const container = scrollContainerRef.current;
      const elementTop = questionElement.offsetTop;
      const containerHeight = container.clientHeight;
      const elementHeight = questionElement.clientHeight;
      const scrollTo = elementTop - (containerHeight / 2) + (elementHeight / 2);
      
      container.scrollTo({
        top: scrollTo,
        behavior: 'smooth'
      });
    }
  };

  // 监听滚动事件，自动更新active状态
  useEffect(() => {
    const handleScroll = () => {
      if (!scrollContainerRef.current) return;
      
      const container = scrollContainerRef.current;
      const containerTop = container.scrollTop;
      const containerHeight = container.clientHeight;
      // 中间偏下的判断线（容器高度的 40% 位置）
      const triggerLine = containerTop + containerHeight * 0.6;
      
      // 找到第一个经过判断线的问题
      let activeQuestion = '';
      
      Object.keys(questionRefs.current).forEach((key) => {
        const element = questionRefs.current[key];
        if (element) {
          const elementTop = element.offsetTop;
          const elementBottom = elementTop + element.clientHeight;
          
          // 如果问题的顶部在判断线上方，且底部在判断线下方，说明问题正在经过判断线
          if (elementTop <= triggerLine && elementBottom >= triggerLine) {
            activeQuestion = key;
          }
        }
      });
      
      if (activeQuestion && activeQuestion !== activeSurveyItem) {
        setActiveSurveyItem(activeQuestion);
      }
    };
    
    const container = scrollContainerRef.current;
    if (container) {
      container.addEventListener('scroll', handleScroll);
      return () => container.removeEventListener('scroll', handleScroll);
    }
  }, [activeSurveyItem]);

  const handleQ1Click = (option: string) => {
    setQ1Answer(option);
  };

  const handleQ2Click = (option: string) => {
    setQ2Answers(prev => 
      prev.includes(option) ? prev.filter(o => o !== option) : [...prev, option]
    );
  };

  const handleQ3Click = (option: string) => {
    setQ3Answers(prev => 
      prev.includes(option) ? prev.filter(o => o !== option) : [...prev, option]
    );
  };

  return (
    <div className="opc-page-container">
      {/* 顶部导航栏 - 与 HomePage 样式一致 */}
      <header className="opc-header">
        {/* 条件显示返回按钮：在问卷页面或从其他页面进入OPC时显示 */}
        {(showBackButton || showSurvey) && (
          <button className="back-button" onClick={showSurvey ? handleBackButton : onBackFromOpc}>
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 15L7 10L12 5" stroke="#000" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </button>
        )}
        <div className="header-left-placeholder"></div>
        <nav className="opc-nav">
          <button onClick={onNavigateToHome}>Home</button>
          <button onClick={onNavigateToAgents}>Agents</button>
          <button onClick={onNavigateToOrders}>Order</button>
          <button className="active">OPC</button>
        </nav>
        <div className="opc-user-profile" onClick={onNavigateToUserConfig}>
          <img src="/user.png" alt="User" width="35" height="35" style={{ objectFit: 'contain' }} />
        </div>
      </header>

      {/* 主要内容区域 */}
      <main className="opc-main-content">
        {showSurvey ? (
          <div className="survey-container">
            {/* 左侧配置菜单 */}
            <aside className="survey-sidebar">
              <div className="survey-sidebar-header">
                <h2>Coffee Market Survey</h2>
                <button className="expand-button">
                  <svg width="24" height="20" viewBox="0 0 26 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M3.38672 19.7725C2.27441 19.7725 1.4305 19.4902 0.85498 18.9258C0.284993 18.3613 0 17.5257 0 16.4189V3.34521C0 2.24398 0.284993 1.41113 0.85498 0.84668C1.4305 0.282227 2.27441 0 3.38672 0H21.8809C22.9932 0 23.8343 0.284993 24.4043 0.85498C24.9798 1.41943 25.2676 2.24951 25.2676 3.34521V16.4189C25.2676 17.5202 24.9798 18.353 24.4043 18.9175C23.8343 19.4875 22.9932 19.7725 21.8809 19.7725H3.38672ZM3.49463 17.9463H21.7729C22.3042 17.9463 22.7109 17.8052 22.9932 17.5229C23.2809 17.2407 23.4248 16.8229 23.4248 16.2695V3.50293C23.4248 2.94401 23.2809 2.5262 22.9932 2.24951C22.7109 1.96729 22.3042 1.82617 21.7729 1.82617H3.49463C2.95231 1.82617 2.54004 1.96729 2.25781 2.24951C1.97559 2.5262 1.83447 2.94401 1.83447 3.50293V16.2695C1.83447 16.8229 1.97559 17.2407 2.25781 17.5229C2.54004 17.8052 2.95231 17.9463 3.49463 17.9463ZM8.35059 18.2534V1.47754H10.0938V18.2534H8.35059ZM6.25879 5.76904H3.93457C3.75749 5.76904 3.60807 5.70817 3.48633 5.58643C3.36458 5.45915 3.30371 5.31527 3.30371 5.15479C3.30371 4.98877 3.36458 4.84489 3.48633 4.72314C3.60807 4.6014 3.75749 4.54053 3.93457 4.54053H6.25879C6.43034 4.54053 6.57699 4.6014 6.69873 4.72314C6.82601 4.84489 6.88965 4.98877 6.88965 5.15479C6.88965 5.31527 6.82601 5.45915 6.69873 5.58643C6.57699 5.70817 6.43034 5.76904 6.25879 5.76904ZM6.25879 8.64111H3.93457C3.75749 8.64111 3.60807 8.58024 3.48633 8.4585C3.36458 8.33675 3.30371 8.19287 3.30371 8.02686C3.30371 7.86084 3.36458 7.71973 3.48633 7.60352C3.60807 7.48177 3.75749 7.4209 3.93457 7.4209H6.25879C6.43034 7.4209 6.57699 7.48177 6.69873 7.60352C6.82601 7.71973 6.88965 7.86084 6.88965 8.02686C6.88965 8.19287 6.82601 8.33675 6.69873 8.4585C6.57699 8.58024 6.43034 8.64111 6.25879 8.64111ZM6.25879 11.5215H3.93457C3.75749 11.5215 3.60807 11.4606 3.48633 11.3389C3.36458 11.2171 3.30371 11.0732 3.30371 10.9072C3.30371 10.7412 3.36458 10.6001 3.48633 10.4839C3.60807 10.3677 3.75749 10.3096 3.93457 10.3096H6.25879C6.43034 10.3096 6.57699 10.3677 6.69873 10.4839C6.82601 10.6001 6.88965 10.7412 6.88965 10.9072C6.88965 11.0732 6.82601 11.2171 6.69873 11.3389C6.57699 11.4606 6.43034 11.5215 6.25879 11.5215Z" fill="#333333"/>
                  </svg>
                </button>
              </div>

              <div className="survey-search-box">
                <input type="text" placeholder="Search" />
                <button className="survey-voice-search">
                  <svg width="12" height="18" viewBox="0 0 12 18" fill="none" xmlns="http://www.w3.org/2000/svg" className="icon-mic">
                    <path d="M0 8.69092V7.00586C0 6.83431 0.0608724 6.68766 0.182617 6.56592C0.304362 6.44417 0.451009 6.3833 0.622559 6.3833C0.799642 6.3833 0.949056 6.44417 1.0708 6.56592C1.19255 6.68766 1.25342 6.83431 1.25342 7.00586V8.64111C1.25342 9.58187 1.4471 10.4064 1.83447 11.1147C2.22184 11.8231 2.76693 12.3737 3.46973 12.7666C4.17253 13.154 4.99707 13.3477 5.94336 13.3477C6.88965 13.3477 7.71143 13.154 8.40869 12.7666C9.11149 12.3737 9.65658 11.8231 10.0439 11.1147C10.4313 10.4064 10.625 9.58187 10.625 8.64111V7.00586C10.625 6.83431 10.6859 6.68766 10.8076 6.56592C10.9294 6.44417 11.0788 6.3833 11.2559 6.3833C11.4274 6.3833 11.5741 6.44417 11.6958 6.56592C11.8175 6.68766 11.8784 6.83431 11.8784 7.00586V8.69092C11.8784 9.77555 11.6543 10.7384 11.2061 11.5796C10.7633 12.4207 10.1436 13.0959 9.34668 13.605C8.5498 14.1086 7.62288 14.4046 6.56592 14.4932V16.4272H9.64551C9.82259 16.4272 9.97201 16.4881 10.0938 16.6099C10.2155 16.7316 10.2764 16.881 10.2764 17.0581C10.2764 17.2297 10.2155 17.3763 10.0938 17.498C9.97201 17.6198 9.82259 17.6807 9.64551 17.6807H2.23291C2.05583 17.6807 1.90641 17.6198 1.78467 17.498C1.66292 17.3763 1.60205 17.2297 1.60205 17.0581C1.60205 16.881 1.66292 16.7316 1.78467 16.6099C1.90641 16.4881 2.05583 16.4272 2.23291 16.4272H5.3125V14.4932C4.25553 14.4046 3.32861 14.1086 2.53174 13.605C1.73486 13.0959 1.1123 12.4207 0.664062 11.5796C0.221354 10.7384 0 9.77555 0 8.69092ZM5.94336 11.563C5.38997 11.563 4.90576 11.4357 4.49072 11.1812C4.07568 10.9266 3.75195 10.5752 3.51953 10.127C3.28711 9.67318 3.1709 9.15023 3.1709 8.55811V3.00488C3.1709 2.41276 3.28711 1.89258 3.51953 1.44434C3.75195 0.99056 4.07568 0.636393 4.49072 0.381836C4.90576 0.127279 5.38997 0 5.94336 0C6.49121 0 6.97266 0.127279 7.3877 0.381836C7.80827 0.636393 8.132 0.99056 8.35889 1.44434C8.59131 1.89258 8.70752 2.41276 8.70752 3.00488V8.55811C8.70752 9.15023 8.59131 9.67318 8.35889 10.127C8.132 10.5752 7.80827 10.9266 7.3877 11.1812C6.97266 11.4357 6.49121 11.563 5.94336 11.563Z" fill="#999999"/>
                  </svg>
                </button>
              </div>

              <div className="survey-menu-section">
                <h3 className="survey-section-title">Consumption Habits</h3>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q1' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q1')}
                >
                  Q1. Drinking frequency
                </button>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q2' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q2')}
                >
                  Q2. Drinking scenarios
                </button>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q3' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q3')}
                >
                  Q3. Buying channels
                </button>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q4' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q4')}
                >
                  Q4. Time periods
                </button>
              </div>

              <div className="survey-menu-section">
                <h3 className="survey-section-title">Product Preferences</h3>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q5' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q5')}
                >
                  Q5.Purchase frequency
                </button>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q6' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q6')}
                >
                  Q6. Flavor preference
                </button>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q7' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q7')}
                >
                  Q7. Temperature preference
                </button>
                <button 
                  className={`survey-menu-item ${activeSurveyItem === 'Q8' ? 'active' : ''}`}
                  onClick={() => handleSurveyItemClick('Q8')}
                >
                  Q8. Coffee beans preference
                </button>
              </div>

              <div className="survey-menu-section">
                <h3 className="survey-section-title">Purchasing Decision Factors</h3>
              </div>
            </aside>

            {/* 右侧内容区域 */}
            <div className="survey-main-content">
              {!showQuestions ? (
              <>
              <div className="survey-info-section">
                <p className="survey-greeting">Dear Respondent,</p>
                <p className="survey-description">
                  Hello! We are conducting market research on coffee consumption habits to better provide you with high-quality products and services. This questionnaire is anonymous, and all data will be used solely for statistical analysis. Please feel free to fill it out based on your true feelings. Thank you for your support and cooperation!
                </p>
                <div className="survey-details">
                  <div className="survey-detail-item"><strong>Amount of questions:</strong>20</div>
                  <div className="survey-detail-item"><strong>Type of questions:</strong> 10 single choices + 5 multiple choices + 5 gap filling</div>
                  <div className="survey-detail-item"><strong>Sensitive questions:</strong> 9 level 1, 8 level 2, 3 level 3</div>
                  <div className="survey-detail-item"><strong>Amount of reward:</strong>$15</div>
                  <div className="survey-detail-item"><strong>Time created:</strong> 10 days ago</div>
                  <div className="survey-detail-item"><strong>Provider:</strong> Luckin Coffee Limited</div>
                  <div className="survey-detail-item"><strong>Status:</strong> 90% Auto filled and waiting for your review</div>
                </div>
              </div>

              <div className="survey-buttons-section">
                <button className="survey-action-btn">Next Questionnaire</button>
                <button className="survey-action-btn">Abandon</button>
                <button className="survey-action-btn review-btn" onClick={() => { setShowQuestions(true); setActiveSurveyItem('Q1'); }}>Review &gt;</button>
              </div>
              </>
              ) : (
              <>
              <div className="survey-questions-section" ref={scrollContainerRef}>
                <div className="question-block" ref={(el) => (questionRefs.current['Q1'] = el)}>
                  <h3 className="question-title">Q1: How often do you drink coffee?</h3>
                  <div className="question-options">
                    <button className={`option-item ${q1Answer === 'option1' ? 'checked' : ''}`} onClick={() => handleQ1Click('option1')}>
                      <span className="checkbox">{q1Answer === 'option1' ? '☑' : '□'}</span>
                      <span className="option-text">Daily (at least 1 cup){q1Answer === 'option1' && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q1Answer === 'option2' ? 'checked' : ''}`} onClick={() => handleQ1Click('option2')}>
                      <span className="checkbox">{q1Answer === 'option2' ? '☑' : '□'}</span>
                      <span className="option-text">3-5 cups per week{q1Answer === 'option2' && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q1Answer === 'option3' ? 'checked' : ''}`} onClick={() => handleQ1Click('option3')}>
                      <span className="checkbox">{q1Answer === 'option3' ? '☑' : '□'}</span>
                      <span className="option-text">1-2 cups per week{q1Answer === 'option3' && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q1Answer === 'option4' ? 'checked' : ''}`} onClick={() => handleQ1Click('option4')}>
                      <span className="checkbox">{q1Answer === 'option4' ? '☑' : '□'}</span>
                      <span className="option-text">Occasionally (less than once a month){q1Answer === 'option4' && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q1Answer === 'option5' ? 'checked' : ''}`} onClick={() => handleQ1Click('option5')}>
                      <span className="checkbox">{q1Answer === 'option5' ? '☑' : '□'}</span>
                      <span className="option-text">Never{q1Answer === 'option5' && <span className="arrow"> &gt;</span>}</span>
                    </button>
                  </div>
                </div>

                <hr className="question-divider" />

                <div className="question-block" ref={(el) => (questionRefs.current['Q2'] = el)}>
                  <h3 className="question-title">Q2. In which scenarios do you usually drink coffee? (Multiple choice)</h3>
                  <div className="question-options">
                    <button className={`option-item ${q2Answers.includes('option1') ? 'checked' : ''}`} onClick={() => handleQ2Click('option1')}>
                      <span className="checkbox">{q2Answers.includes('option1') ? '☑' : '□'}</span>
                      <span className="option-text">For work/study focus (pick-me-up){q2Answers.includes('option1') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q2Answers.includes('option2') ? 'checked' : ''}`} onClick={() => handleQ2Click('option2')}>
                      <span className="checkbox">{q2Answers.includes('option2') ? '☑' : '□'}</span>
                      <span className="option-text">Social gatherings (with friends/colleagues){q2Answers.includes('option2') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q2Answers.includes('option3') ? 'checked' : ''}`} onClick={() => handleQ2Click('option3')}>
                      <span className="checkbox">{q2Answers.includes('option3') ? '☑' : '□'}</span>
                      <span className="option-text">Relaxation (reading/watching shows){q2Answers.includes('option3') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q2Answers.includes('option4') ? 'checked' : ''}`} onClick={() => handleQ2Click('option4')}>
                      <span className="checkbox">{q2Answers.includes('option4') ? '☑' : '□'}</span>
                      <span className="option-text">Paired with a meal (breakfast/afternoon tea){q2Answers.includes('option4') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q2Answers.includes('option5') ? 'checked' : ''}`} onClick={() => handleQ2Click('option5')}>
                      <span className="checkbox">{q2Answers.includes('option5') ? '☑' : '□'}</span>
                      <span className="option-text">Business meetings{q2Answers.includes('option5') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q2Answers.includes('option6') ? 'checked' : ''}`} onClick={() => handleQ2Click('option6')}>
                      <span className="checkbox">{q2Answers.includes('option6') ? '☑' : '□'}</span>
                      <span className="option-text">Other (please specify: ______){q2Answers.includes('option6') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                  </div>
                </div>

                <hr className="question-divider" />

                <div className="question-block" ref={(el) => (questionRefs.current['Q3'] = el)}>
                  <h3 className="question-title">Q3. Where do you often purchase coffee? (Multiple choice)</h3>
                  <div className="question-options">
                    <button className={`option-item ${q3Answers.includes('option1') ? 'checked' : ''}`} onClick={() => handleQ3Click('option1')}>
                      <span className="checkbox">{q3Answers.includes('option1') ? '☑' : '□'}</span>
                      <span className="option-text">Chain coffee shops (e.g., Starbucks, Luckin, Costa){q3Answers.includes('option1') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q3Answers.includes('option2') ? 'checked' : ''}`} onClick={() => handleQ3Click('option2')}>
                      <span className="checkbox">{q3Answers.includes('option2') ? '☑' : '□'}</span>
                      <span className="option-text">Convenience stores (e.g., 7-Eleven, FamilyMart, Lawson){q3Answers.includes('option2') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q3Answers.includes('option3') ? 'checked' : ''}`} onClick={() => handleQ3Click('option3')}>
                      <span className="checkbox">{q3Answers.includes('option3') ? '☑' : '□'}</span>
                      <span className="option-text">Fast-food restaurants (e.g., McDonald's, KFC){q3Answers.includes('option3') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q3Answers.includes('option4') ? 'checked' : ''}`} onClick={() => handleQ3Click('option4')}>
                      <span className="checkbox">{q3Answers.includes('option4') ? '☑' : '□'}</span>
                      <span className="option-text">Online e-commerce (buying beans, drip bags, instant coffee){q3Answers.includes('option4') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q3Answers.includes('option5') ? 'checked' : ''}`} onClick={() => handleQ3Click('option5')}>
                      <span className="checkbox">{q3Answers.includes('option5') ? '☑' : '□'}</span>
                      <span className="option-text">Vending machines{q3Answers.includes('option5') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q3Answers.includes('option6') ? 'checked' : ''}`} onClick={() => handleQ3Click('option6')}>
                      <span className="checkbox">{q3Answers.includes('option6') ? '☑' : '□'}</span>
                      <span className="option-text">Homemade (coffee machine/pour-over){q3Answers.includes('option6') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                    <button className={`option-item ${q3Answers.includes('option7') ? 'checked' : ''}`} onClick={() => handleQ3Click('option7')}>
                      <span className="checkbox">{q3Answers.includes('option7') ? '☑' : '□'}</span>
                      <span className="option-text">Other (please specify: ______){q3Answers.includes('option7') && <span className="arrow"> &gt;</span>}</span>
                    </button>
                  </div>
                </div>

                <hr className="question-divider" />
              </div>

              <div className="survey-buttons-section">
                <button className="survey-action-btn">Next Question</button>
              </div>
              </>
              )}
            </div>
          </div>
        ) : (
        <div className="opc-grid-container">
          {/* 左侧部分 - Available Works */}
          <div className="opc-column left-column">
            <h1 className="opc-main-title">Available Works</h1>
            
            {/* Gaming Product Survey */}
            <div className="opc-work-card">
              <img src="/coffee.png" alt="Gaming Product Survey" className="work-card-image" />
              <div className="work-card-content">
                <button className="work-card-title-btn" onClick={() => setShowSurvey(true)}>
                  Coffee Market Research
                </button>
                <div className="work-card-bottom">
                  <div className="work-card-left">
                    <div className="work-card-price">$8.6</div>
                    <div className="work-card-time"><strong>2 days</strong> left</div>
                  </div>
                  <div className="work-card-right">
                    <div className="work-card-meta"><strong>60</strong> Questions</div>
                    <div className="work-card-meta"><strong>95%</strong> has filled</div>
                    <div className="work-card-meta">in by your agent</div>
                  </div>
                </div>
              </div>
            </div>

            {/* Animation Design Task */}
            <div className="opc-work-card">
              <img src="/animation.png" alt="Animation Design Task" className="work-card-image" />
              <div className="work-card-content">
                <h3 className="work-card-title">Animation Design Task</h3>
                <div className="work-card-bottom">
                  <div className="work-card-left">
                    <div className="work-card-price">$7.54</div>
                    <div className="work-card-time"><strong>2 days</strong> left</div>
                  </div>
                  <div className="work-card-right">
                    <div className="work-card-meta"><strong>3</strong> Subtasks</div>
                    <div className="work-card-meta"><strong>60%</strong> has done</div>
                    <div className="work-card-meta">by your agent</div>
                  </div>
                </div>
              </div>
            </div>

            {/* Social Investigation */}
            <div className="opc-work-card">
              <img src="/social-science.png" alt="Social Investigation" className="work-card-image" />
              <div className="work-card-content">
                <h3 className="work-card-title">Social Investigation</h3>
                <div className="work-card-bottom">
                  <div className="work-card-left">
                    <div className="work-card-price">$10.5</div>
                    <div className="work-card-time"><strong>2 days</strong> left</div>
                  </div>
                  <div className="work-card-right">
                    <div className="work-card-meta"><strong>60</strong> Questions</div>
                    <div className="work-card-meta"><strong>95%</strong> has filled</div>
                    <div className="work-card-meta">in by your agent</div>
                  </div>
                </div>
              </div>
            </div>

            {/* User Research Survey */}
            <div className="opc-work-card">
              <img src="/user-research.png" alt="User Research Survey" className="work-card-image" />
              <div className="work-card-content">
                <h3 className="work-card-title">User Research Survey</h3>
                <div className="work-card-bottom">
                  <div className="work-card-left">
                    <div className="work-card-price">$12.73</div>
                    <div className="work-card-time"><strong>2 days</strong> left</div>
                  </div>
                  <div className="work-card-right">
                    <div className="work-card-meta"><strong>60</strong> Questions</div>
                    <div className="work-card-meta"><strong>95%</strong> has filled</div>
                    <div className="work-card-meta">in by your agent</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* 右侧部分 */}
          <div className="opc-column right-column">
            {/* My OPC Section */}
            <div className="my-opc-section">
              <h1 className="opc-main-title">My OPC</h1>
              <div className="opc-summary-card">
                <div className="opc-card-left">
                  <div className="opc-price">$179.49</div>
                  <div className="opc-price-sub">+$23.86 today</div>
                  <div className="opc-meta"><strong>43</strong>works adopted</div>
                  <div className="opc-meta"><strong>+3</strong>works today</div>
                </div>
                <div className="opc-card-right">
                  <div className="opc-logo-and-status">
                    <button 
                      className="opc-logo-circle" 
                      onClick={handleLogoClick}
                      style={{ 
                        border: 'none', 
                        background: 'transparent', 
                        padding: 0, 
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}
                    >
                      {showPlayIcon ? (
                        <img 
                          src="/play.png" 
                          alt="Play" 
                          width="34" 
                          height="34" 
                          style={{ objectFit: 'contain' }} 
                        />
                      ) : (
                        <svg width="54" height="54" viewBox="0 0 54 54" fill="none" xmlns="http://www.w3.org/2000/svg">
                          <path d="M27 3.375C22.3274 3.375 17.7598 4.76058 13.8747 7.35653C9.98955 9.95248 6.96148 13.6422 5.17336 17.9591C3.38524 22.276 2.91738 27.0262 3.82896 31.609C4.74053 36.1918 6.9906 40.4014 10.2946 43.7054C13.5986 47.0094 17.8082 49.2595 22.391 50.171C26.9738 51.0826 31.724 50.6148 36.0409 48.8266C40.3578 47.0385 44.0475 44.0105 46.6435 40.1253C49.2394 36.2402 50.625 31.6726 50.625 27C50.625 20.7343 48.1359 14.7251 43.7054 10.2946C39.2749 5.86405 33.2657 3.375 27 3.375ZM37.125 33.75C37.125 34.6451 36.7694 35.5035 36.1365 36.1365C35.5036 36.7694 34.6451 37.125 33.75 37.125H20.25C19.3549 37.125 18.4965 36.7694 17.8635 36.1365C17.2306 35.5035 16.875 34.6451 16.875 33.75V20.25C16.875 19.3549 17.2306 18.4964 17.8635 17.8635C18.4965 17.2306 19.3549 16.875 20.25 16.875H33.75C34.6451 16.875 35.5036 17.2306 36.1365 17.8635C36.7694 18.4964 37.125 19.3549 37.125 20.25V33.75Z" fill="#EF1717"/>
                        </svg>
                      )}
                    </button>
                    <div className="opc-status">Your OPC agent is working and making money for you</div>
                  </div>
                  <div className="opc-work-stats">
                    <div className="stat-item"><strong>13</strong> works done today</div>
                    <div className="stat-item"><strong>+25</strong> records added today</div>
                  </div>
                </div>
              </div>
            </div>

            {/* My Works Section */}
            <div className="my-works-section">
              <h1 className="opc-main-title">My Works</h1>
              
              {/* Shopping Survey */}
              <div className="opc-work-card">
                <img src="/cart-pic.png" alt="Shopping Survey" className="work-card-image" />
                <div className="work-card-content">
                  <h3 className="work-card-title">Shopping Survey</h3>
                  <div className="work-card-bottom">
                    <div className="work-card-left">
                      <div className="work-card-price">$8.54</div>
                    </div>
                    <div className="work-card-right">
                      <div className="work-card-meta"><strong>60</strong> Questions</div>
                      <div className="work-card-meta"><strong>90%</strong> adopted</div>
                      <div className="work-card-meta"><strong>2 weeks</strong> ago</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Poster Design Task */}
              <div className="opc-work-card">
                <img src="/movie.png" alt="Poster Design Task" className="work-card-image" />
                <div className="work-card-content">
                  <h3 className="work-card-title">Poster Design Task</h3>
                  <div className="work-card-bottom">
                    <div className="work-card-left">
                      <div className="work-card-price">$8.54</div>
                    </div>
                    <div className="work-card-right">
                      <div className="work-card-meta"><strong>60</strong> Questions</div>
                      <div className="work-card-meta"><strong>90%</strong> adopted</div>
                      <div className="work-card-meta"><strong>2 weeks</strong> ago</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Music Preference Survey */}
              <div className="opc-work-card">
                <img src="/music.png" alt="Music Preference Survey" className="work-card-image" />
                <div className="work-card-content">
                  <h3 className="work-card-title">Music Preference Survey</h3>
                  <div className="work-card-bottom">
                    <div className="work-card-left">
                      <div className="work-card-price">$8.54</div>
                    </div>
                    <div className="work-card-right">
                      <div className="work-card-meta"><strong>60</strong> Questions</div>
                      <div className="work-card-meta"><strong>90%</strong> adopted</div>
                      <div className="work-card-meta"><strong>2 weeks</strong> ago</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        )}
      </main>

      {/* 底部输入栏 - 与 AgentsPage 一致 */}
      <footer className="opc-footer">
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

export default OpcPage;
