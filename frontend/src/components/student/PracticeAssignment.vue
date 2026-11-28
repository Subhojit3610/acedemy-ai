<template>
  <div class="practice-app-container">
    <!-- Sidebar -->
    <div :class="['practice-dashboard-sidebar', { 'practice-dashboard-collapsed': isSidebarCollapsed }]">
      <div class="practice-dashboard-sidebar-toggle" @click="toggleSidebar">
        <span>{{ isSidebarCollapsed ? '→' : 'CLOSE' }}</span>
      </div>
      
      <div class="practice-dashboard-sidebar-content">
        <div class="practice-dashboard-sidebar-items">
          
          <router-link to="/student/CourseDashboard" class="practice-dashboard-sidebar-item">
            <img src="@/assets/house.svg" alt="Dashboard" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">DASHBOARD</span>
          </router-link>
          
          <router-link to="/student/ChatBot" class="practice-dashboard-sidebar-item">
            <img src="@/assets/ai-assistant.svg" alt="AI Assistant" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">AI ASSISTANT</span>
          </router-link>
          
          <router-link to="/student/SupportTicket" class="practice-dashboard-sidebar-item">
            <img src="@/assets/ticket.svg" alt="Support" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">SUPPORT</span>
          </router-link>
        </div>
        
        <div class="practice-dashboard-separator"></div>
        
        <div class="practice-dashboard-profile-section">
          <div class="practice-dashboard-profile-icon">
            <span>A</span>
          </div>
          <span v-if="!isSidebarCollapsed">MY PROFILE</span>
        </div>
      </div>
    </div>

    <div :class="['practice-dashboard-main-content', { 'collapsed': isSidebarCollapsed }]">
      <!-- Header -->
      <div class="practice-dashboard-header">
        <div class="practice-dashboard-left">
          <div class="practice-dashboard-header-group">
            <div class="practice-dashboard-logo">
              <img src="@/assets/header-logo.png" alt="Acedemy" />
            </div>
            <div class="practice-dashboard-course-name">{{ courseName || 'LOADING COURSE...' }}</div>
          </div>
        </div>
        <div class="practice-dashboard-user-info">
          <span class="practice-dashboard-user-id">{{ username || '2XFXXXXXX' }}</span>
          <button class="practice-dashboard-sign-out-btn" @click="signOut">SIGN OUT</button>
        </div>
      </div>

      <div class="practice-content-area">
          <div class="practice-nav-menu">
            <!-- Back button -->
            <div class="back-button" @click="goBack">
              <span>← Back</span>
            </div>
            
            <!-- Week 1 with dropdown -->
            <div class="nav-group">
              <div class="nav-item parent" @click="toggleWeek('week1')">
                <span>Week 1</span>
                <span class="dropdown-arrow" :class="{ 'rotated': expandedWeeks.week1 }">▼</span>
              </div>
              <div class="nav-submenu" v-show="expandedWeeks.week1">
                <div :class="['nav-subitem', { active: currentSection === 'week1_practice' }]" @click="currentSection = 'week1_practice'">Practice Assignment</div>
              </div>
            </div>
          </div>
  
          <div class="practice-assignment-content">
            <div class="assignment-header">
              <h1 v-if="currentSection === 'week1_practice'">WEEK 1 - PRACTICE ASSIGNMENT</h1>
            </div>

            <!-- Questions Section -->
            <div class="practice-questions-container" v-if="currentSection === 'week1_practice'">
              <div v-if="loading" class="loading-state">
                Loading questions...
              </div>
              <div v-else-if="error" class="error-state">
                {{ error }}
              </div>
              <div v-else>
                <div v-for="(question, qIndex) in questions" :key="question.id" class="practice-question-box">
                  <h3>Question {{ qIndex + 1 }}</h3>
                  <p class="practice-question-text">{{ question.text }}</p>
                  
                  <div class="practice-options-container">
                    <div v-for="(option, oIndex) in question.options" :key="oIndex" class="practice-option">
                      <input 
                        type="radio" 
                        :id="'q'+question.id+'o'+oIndex" 
                        :name="'question'+question.id"
                        v-model="question.selectedOption"
                        :value="oIndex"
                      >
                      <label :for="'q'+question.id+'o'+oIndex">{{ option }}</label>
                    </div>
                  </div>
                </div>
              </div>
              <!-- Add buttons container after questions - Removed Show Practice Problems button -->
              <div class="practice-button-container">
                <button class="practice-btn" @click="submitAssignment" :disabled="submitting">
                  {{ submitting ? 'Submitting...' : 'Submit' }}
                </button>
                <button class="practice-btn" @click="getEvaluationFeedback" v-if="resultsSubmitted">
                  Get Detailed Feedback
                </button>
              </div>

              <!-- Score display section - Changed to non-modal -->
              <div v-if="showScore" class="score-container">
                <div class="score-card">
                  <h2>Your Score</h2>
                  <div class="score-number">{{ score }}/{{ totalQuestions }}</div>
                  <div class="score-percentage">{{ scorePercentage }}%</div>
                  <div class="score-message">{{ scoreMessage }}</div>
                  <div class="answers-review">
                    <div v-for="(question, index) in questions" :key="index" 
                         :class="['answer-item', question.isCorrect ? 'correct' : 'incorrect']">
                      <span class="question-number">Q{{ index + 1 }}</span>
                      <span class="status-icon">{{ question.isCorrect ? '✓' : '✗' }}</span>
                    </div>
                  </div>
                </div>
              </div>
              <!-- Add feedback section with improved loading state -->
              <div v-if="showFeedback" class="feedback-container">
                <h2>Detailed Feedback</h2>
                <div v-if="loadingFeedback" class="loading-feedback">
                  <div class="loading-spinner"></div>
                  <p>{{ loadingMessage }}</p>
                  <div class="loading-progress-bar">
                    <div :style="{ width: loadingProgress + '%' }" class="loading-progress"></div>
                  </div>
                  <p class="loading-tip">AI analysis may take up to 2-3 minutes for detailed personalized feedback</p>
                  <button v-if="loadingFeedback && loadingDuration > 60" class="retry-btn" @click="retryEvaluation">
                    Retry Request {{ retryCount > 0 ? `(${retryCount}/${maxRetries})` : '' }}
                  </button>
                </div>
                <div v-else>
                  <div v-for="(feedback, index) in evaluationFeedback" :key="index" class="feedback-item">
                    <h3>Question {{ index + 1 }}</h3>
                    <div class="feedback-content">
                      <div class="question-section">
                        <p class="question-text">{{ feedback.question }}</p>
                        <div class="answers-comparison">
                          <div class="correct-answer">
                            <strong>Correct Answer:</strong>
                            <p>{{ feedback.correct_answer }}</p>
                          </div>
                          <div class="student-answer">
                            <strong>Your Answer:</strong>
                            <p>{{ feedback.student_answer }}</p>
                          </div>
                        </div>
                      </div>
                      
                      <!-- Existing feedback sections -->
                      <div v-if="feedback.feedback.mistakes" v-html="formatMistakes(feedback.feedback.mistakes)" class="mistakes-section"></div>
                      <div v-if="feedback.feedback.questions" class="practice-questions-section">
                        <strong class="feedback-heading">Extra Practice Questions:</strong>
                        <div v-html="formatQuestions(feedback.feedback.questions)" class="questions-content"></div>
                        
                        <!-- Add View Answer button for each question -->
                        <div class="answer-actions" v-if="feedback.feedback.answers">
                          <button 
                            v-if="!questionAnswersVisible[index]" 
                            @click="showAnswers(index)" 
                            class="view-answer-btn"
                          >
                            View Answers
                          </button>
                          
                          <!-- Display answers when button is clicked -->
                          <div v-if="questionAnswersVisible[index]" class="answers-section">
                            <strong class="feedback-heading">Correct Answers:</strong>
                            <div v-html="formatAnswers(feedback.feedback.answers)" class="answers-content"></div>
                            <button @click="hideAnswers(index)" class="hide-answer-btn">Hide Answers</button>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>

<script>
import axios from 'axios';

export default {
  name: 'PracticeAssignment',
  
  props: {
    courseId: {
      type: [String, Number],
      required: false
    }
  },
  data() {
    return {
      isSidebarCollapsed: true, 
      currentSection: 'week1_practice',
      expandedWeeks: {
        week1: true,
        week2: false
      },
      questions: [], 
      loading: false,
      error: null,
      courseName: '',
      username: '',
      showScore: false,
      resultsSubmitted: false,
      score: 0,
      totalQuestions: 0,
      scoreMessage: '',
      showFeedback: false,
      loadingFeedback: false,
      loadingProgress: 0,
      loadingMessage: 'Analyzing your answers...',
      loadingDuration: 0,
      loadingTimer: null,
      evaluationFeedback: [],
      retryCount: 0,
      maxRetries: 3,
      user_id: localStorage.getItem('user_id') || null,
      submitting: false,
      week_id: null, // Add week_id to store the value from backend
      previouslySubmitted: false,
      questionAnswersVisible: {}, // Track visibility of answers for each question
    };
  },
  computed: {
    scorePercentage() {
      return ((this.score / this.totalQuestions) * 100).toFixed(0);
    }
  },
  methods: {
    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed;
      localStorage.setItem('sidebarCollapsed', JSON.stringify(this.isSidebarCollapsed));
    },
    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    },
    async fetchUserResponses() {
      if (!this.week_id || !this.user_id) {
        console.log('Cannot fetch responses: Missing week_id or user_id');
        return;
      }
      
      try {
        const response = await axios.get(`${this.$baseUrl}/api/responses/${this.week_id}`);
        console.log('Fetched responses:', response.data);

        if (response.data?.questions) {
          const userId = parseInt(this.user_id);
          let userHasResponses = false;
          
          this.score = 0;
          this.totalQuestions = this.questions.length;

          for (const questionData of response.data.questions) {
            // Check for both practice and graded responses
            const userResponse = questionData.student_responses.find(r => 
              r.user_id === userId && 
              (r.assignment_type === 'pa' || r.assignment_type === 'ga')
            );
            
            if (userResponse) {
              userHasResponses = true;
              
              const matchingQuestion = this.questions.find(q => q.id === questionData.question_id);
              if (matchingQuestion) {
                matchingQuestion.selectedOption = userResponse.option_index;
                matchingQuestion.isCorrect = userResponse.selected_option_id === questionData.correct_option;
                if (matchingQuestion.isCorrect) this.score++;
              }
            }
          }
          
          if (userHasResponses) {
            this.previouslySubmitted = true;
            this.resultsSubmitted = true;
            this.showScore = true;
            
            const percentage = (this.score / this.totalQuestions) * 100;
            this.scoreMessage = this.getScoreMessage(percentage);

            // Store submission state in localStorage
            localStorage.setItem(`week${this.week_id}_submitted`, 'true');
            localStorage.setItem(`week${this.week_id}_score`, this.score.toString());
          }
        }
      } catch (err) {
        if (err.response?.status === 404) {
          console.log('No responses found for this week');
        } else {
          console.error('Error fetching user responses:', err);
        }
      }
    },
    async fetchMCQQuestions() {
      try {
        this.loading = true;
        this.error = null;
        
        let weekId = 1;
        if (this.currentSection.includes('week')) {
          const weekMatch = this.currentSection.match(/week(\d+)/i);
          if (weekMatch && weekMatch[1]) {
            weekId = parseInt(weekMatch[1]);
          }
        }
        
        console.log(`Fetching practice MCQ questions for week ${weekId}`);
        
        const response = await axios.get(
          `${this.$baseUrl}/api/mcq-questions/week/${weekId}`,
          { 
            params: { 
              courseId: this.courseId,
              assignmentType: 'pa'
            }
          }
        );
        
        if (response.data && Array.isArray(response.data)) {
          const practiceQuestions = response.data.filter(q => q.assignment_type === 'pa');
          
          this.questions = practiceQuestions.map(q => ({
            id: q.id,
            text: q.question,
            mcq_options: q.mcq_options || [], // Store full option objects
            options: q.mcq_options ? q.mcq_options.map(opt => opt.option) : [],
            selectedOption: null,
            correctOption: q.correct_option,
            week_id: q.week_id,
            lecture_id: q.lecture_id
          }));

          console.log('Processed questions:', this.questions); // Debug log
          
          if (this.questions.length > 0 && this.questions[0].week_id) {
            this.week_id = this.questions[0].week_id;
            await this.fetchUserResponses();
            this.loadResponsesFromStorage(); // Load saved responses after fetching
          } else {
            this.week_id = weekId;
          }
        }
      } catch (err) {
        console.error('Error fetching MCQ questions:', err);
        this.error = 'Failed to load questions. Please try again.';
      } finally {
        this.loading = false;
      }
    },
    async submitAssignment() {
      if (!this.questions.every(q => q.selectedOption !== null)) {
        alert('Please answer all questions before submitting!');
        return;
      }

      try {
        this.submitting = true;
        const userId = parseInt(this.user_id) || 1;
        const weekId = this.week_id || 1;

        // Make sure mcq_options exists and has the selected option
        const responses = this.questions.map(q => {
          const selectedOption = q.mcq_options[q.selectedOption];
          if (!selectedOption) {
            throw new Error(`Invalid option selected for question ${q.id}`);
          }
          
          return {
            question_id: parseInt(q.id),
            response_id: parseInt(selectedOption.id),
            assignment_type: 'pa'
          };
        });

        console.log('Submitting responses:', responses); // Debug log

        await axios.post(
          `${this.$baseUrl}/api/student_responses/${userId}/${weekId}`,
          responses,
          { headers: { 'Content-Type': 'application/json' } }
        );

        // Calculate score
        this.totalQuestions = this.questions.length;
        this.score = 0;
        
        this.questions.forEach(question => {
          const selectedOption = question.mcq_options[question.selectedOption];
          question.isCorrect = selectedOption && question.correctOption === selectedOption.id;
          if (question.isCorrect) this.score++;
        });

        const percentage = (this.score / this.totalQuestions) * 100;
        this.scoreMessage = this.getScoreMessage(percentage);
        this.showScore = true;
        this.resultsSubmitted = true;

        // After successful submission, save to localStorage
        this.saveResponsesToStorage();

      } catch (err) {
        console.error('Error submitting assignment:', err);
        alert('Failed to submit assignment. Please try again.');
      } finally {
        this.submitting = false;
      }
    },
    async getEvaluationFeedback(isRetry = false) {
      if (!this.questions || this.questions.length === 0) {
        console.error('No questions to evaluate');
        return;
      }
      
      try {
        this.loadingFeedback = true;
        this.showFeedback = true;
        
        if (!isRetry) {
          this.loadingProgress = 0;
          this.loadingDuration = 0;
          this.retryCount = 0;
          this.loadingMessage = 'Analyzing your answers...';
        } else {
          this.retryCount++;
          this.loadingMessage = `Retry attempt ${this.retryCount}...`;
        }
        
        this.startLoadingTimer();
        
        // Prepare submissions with correct answers for all questions
        const submissions = this.questions.map(q => {
          const correctOptionIndex = q.mcq_options.findIndex(opt => opt.id === q.correctOption);
          const selectedOptionIndex = q.selectedOption;
          
          return {
            assignment_question: q.text,
            correct_answer: correctOptionIndex >= 0 ? q.options[correctOptionIndex] : 'Not available',
            student_answer: selectedOptionIndex >= 0 ? q.options[selectedOptionIndex] : 'No answer provided'
          };
        });
        
        const timeout = isRetry ? 180000 : 120000;
        
        const response = await axios.post(
          `${this.$baseUrl}/api/evaluate-practice`,
          { submissions },
          { timeout: timeout }
        );
        
        if (response.data && response.data.evaluations) {
          // Combine the feedback with the submission data
          this.evaluationFeedback = submissions.map((submission, index) => ({
            question: submission.assignment_question,
            correct_answer: submission.correct_answer,
            student_answer: submission.student_answer,
            feedback: response.data.evaluations[index]?.feedback || {}
          }));
          
          this.loadingMessage = 'Feedback received!';
          this.loadingProgress = 100;
        }
        
      } catch (err) {
        console.error('Error getting evaluation feedback:', err);
        
        if (err.code === 'ERR_CANCELED') {
          this.loadingMessage = 'Request was canceled. Please try again.';
        } else if (err.code === 'ECONNABORTED') {
          this.loadingMessage = 'The request timed out. AI analysis can take up to 3 minutes for complex answers. You can retry or wait longer.';
        } else if (err.response) {
          this.loadingMessage = `Server error: ${err.response.status}. Please try again later.`;
        } else if (err.request) {
          this.loadingMessage = 'No response received from server. Check your connection and try again.';
        } else {
          this.loadingMessage = 'Failed to get detailed feedback. Please try again later.';
        }
      } finally {
        this.stopLoadingTimer();
        if (this.evaluationFeedback.length > 0) {
          this.loadingFeedback = false;
        }
      }
    },
    
    startLoadingTimer() {
      this.stopLoadingTimer(); 
      this.loadingTimer = setInterval(() => {
        this.loadingDuration++;
        
        if (this.loadingDuration < 20) {
          this.loadingProgress = Math.min(20, this.loadingDuration);
        } else if (this.loadingDuration < 60) {
          this.loadingProgress = Math.min(50, 20 + (this.loadingDuration - 20) * 0.75);
        } else if (this.loadingDuration < 120) {
          this.loadingProgress = Math.min(80, 50 + (this.loadingDuration - 60) * 0.5);
        } else {
          this.loadingProgress = Math.min(95, 80 + (this.loadingDuration - 120) * 0.15);
        }
        
        if (this.loadingDuration === 15) {
          this.loadingMessage = 'AI is analyzing your answers in detail...';
        } else if (this.loadingDuration === 40) {
          this.loadingMessage = 'Creating personalized feedback...';
        } else if (this.loadingDuration === 70) {
          this.loadingMessage = 'This is taking longer than expected...';
        } else if (this.loadingDuration === 100) {
          this.loadingMessage = 'AI is generating practice problems based on your answers...';
        } else if (this.loadingDuration === 150) {
          this.loadingMessage = 'Almost there. Finalizing your feedback...';
        }
      }, 1000);
    },
    
    stopLoadingTimer() {
      if (this.loadingTimer) {
        clearInterval(this.loadingTimer);
        this.loadingTimer = null;
      }
    },
    
    retryEvaluation() {
      if (this.retryCount < this.maxRetries) {
        this.getEvaluationFeedback(true);
      } else {
        alert('Maximum retry attempts reached. Please try again later or contact support if the issue persists.');
      }
    },
    formatMistakes(mistakesText) {
      if (!mistakesText) return '';
      
      return mistakesText
        .replace(/\*\*Mistakes Identified:\*\*/g, '<strong class="feedback-heading">Mistakes Identified:</strong>')
        .replace(/- (.*?)(?=\n|$)/g, '<li>$1</li>')
        .replace(/\n\n/g, '<br>')
        .replace(/<li>/g, '<ul><li>')
        .replace(/<\/li>\n/g, '</li></ul>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    },
    
    formatQuestions(questionsText) {
      if (!questionsText) return '';
      
      return questionsText
        .replace(/(\d+)\.\s+(.*?)(?=\n|$)/g, '<div class="practice-question"><span class="question-number">$1.</span> <span class="question-text">$2</span></div>')
        .replace(/\n\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    },
    
    formatAnswers(answersText) {
      if (!answersText) return '';
      
      return answersText
        .replace(/(\d+)\.\s+(.*?)(?=\n|$)/g, '<div class="answer-item"><span class="answer-number">$1.</span> <span class="answer-text">$2</span></div>')
        .replace(/\n\n/g, '<br>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    },
    
    showAnswers(questionIndex) {
      this.$set(this.questionAnswersVisible, questionIndex, true);
    },
    
    hideAnswers(questionIndex) {
      this.$set(this.questionAnswersVisible, questionIndex, false);
    },
    
    formatFeedback(feedbackText) {
      if (!feedbackText) return '';
      
      if (typeof feedbackText === 'object') {
        const combined = [];
        if (feedbackText.mistakes) combined.push(feedbackText.mistakes);
        if (feedbackText.questions) combined.push('**Extra Practice Questions:**\n' + feedbackText.questions);
        return this.formatMistakes(combined.join('\n\n'));
      }
      
      return feedbackText
        .replace(/\*\*Mistakes Identified:\*\*/g, '<strong class="feedback-heading">Mistakes Identified:</strong>')
        .replace(/\*\*Extra Practice Questions:\*\*/g, '<strong class="feedback-heading">Extra Practice Questions:</strong>')
        .replace(/\*\*Correct Answers for Practice Questions:\*\*/g, '<strong class="feedback-heading">Correct Answers:</strong>')
        .replace(/- (.*?)(?=\n|$)/g, '<li>$1</li>')
        .replace(/\n\n/g, '<br>')
        .replace(/<li>/g, '<ul><li>')
        .replace(/<\/li>\n/g, '</li></ul>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    },
    toggleWeek(week) {
      this.expandedWeeks[week] = !this.expandedWeeks[week];
    },
    async getCourseDetails() {
      try {
        if (this.courseId) {
          const response = await axios.get(`${this.$baseUrl}/api/courses/${this.courseId}`);
          
          if (response.data && response.data.course_name) {
            this.courseName = response.data.course_name;
            localStorage.setItem('courseName', this.courseName);
            
            if (response.data.user && response.data.user.username) {
              this.username = response.data.user.username;
              localStorage.setItem('username', this.username);
                            
              if (response.data.user.id) {
                this.user_id = response.data.user.id;
                localStorage.setItem('user_id', this.user_id);
              }
            }
          }
        }
      } catch (err) {
        console.error('Error fetching course details:', err);
      }
    },
    getScoreMessage(percentage) {
      if (percentage === 100) return 'Perfect! Excellent work!';
      if (percentage >= 80) return 'Great job! Keep it up!';
      if (percentage >= 60) return 'Good effort! Room for improvement.';
      return 'Keep practicing! You can do better.';
    },
    goBack() {
      this.$router.push('/student/CourseContent');
    },
    saveResponsesToStorage() {
      const storageKey = `pa_responses_${this.courseId}_week${this.week_id}`;
      const responseData = {
        questions: this.questions.map(q => ({
          id: q.id,
          selectedOption: q.selectedOption,
          isCorrect: q.isCorrect
        })),
        score: this.score,
        totalQuestions: this.totalQuestions,
        submittedAt: new Date().toISOString()
      };
      localStorage.setItem(storageKey, JSON.stringify(responseData));
    },
    loadResponsesFromStorage() {
      const storageKey = `pa_responses_${this.courseId}_week${this.week_id}`;
      const savedData = localStorage.getItem(storageKey);
      
      if (savedData) {
        try {
          const responseData = JSON.parse(savedData);
          
          // Restore question states
          responseData.questions.forEach(saved => {
            const question = this.questions.find(q => q.id === saved.id);
            if (question) {
              question.selectedOption = saved.selectedOption;
              question.isCorrect = saved.isCorrect;
            }
          });

          // Restore score and state
          this.score = responseData.score;
          this.totalQuestions = responseData.totalQuestions;
          this.showScore = true;
          this.resultsSubmitted = true;
          this.previouslySubmitted = true;

          const percentage = (this.score / this.totalQuestions) * 100;
          this.scoreMessage = this.getScoreMessage(percentage);
        } catch (err) {
          console.error('Error loading saved responses:', err);
        }
      }
    }
  },
  watch: {
    currentSection(newSection) {
      if (newSection.includes('practice')) {
        this.fetchMCQQuestions();
      }
    }
  },
  created() {
    const savedState = localStorage.getItem('sidebarCollapsed');
    if (savedState !== null) {
      this.isSidebarCollapsed = JSON.parse(savedState);
    }
    
    this.courseName = localStorage.getItem('courseName') || 'LOADING COURSE...';
    this.username = localStorage.getItem('username') || '2XFXXXXXX';
    
    this.fetchMCQQuestions();
    if (this.courseId) {
      this.getCourseDetails();
    }

    // Check localStorage for previous submissions
    const currentWeek = this.currentSection.match(/week(\d+)/i);
    if (currentWeek && currentWeek[1]) {
      const weekId = parseInt(currentWeek[1]);
      const wasSubmitted = localStorage.getItem(`week${weekId}_submitted`) === 'true';
      if (wasSubmitted) {
        this.previouslySubmitted = true;
        this.resultsSubmitted = true;
        this.showScore = true;
        this.score = parseInt(localStorage.getItem(`week${weekId}_score`) || '0');
        this.totalQuestions = this.questions.length;
        const percentage = (this.score / this.totalQuestions) * 100;
        this.scoreMessage = this.getScoreMessage(percentage);
      }
    }
  },
  mounted() {
    this.isSidebarCollapsed = JSON.parse(localStorage.getItem('sidebarCollapsed')) || false;
    this.fetchMCQQuestions();
    this.getCourseDetails();
  },
  beforeDestroy() {
    this.stopLoadingTimer();
  }
};
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: 'Arial', sans-serif;
}

.practice-dashboard-sidebar {
  width: 180px;
  height: 100vh;
  background-color: white;
  border-right: 1px solid #e0e0e0;
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.05);
  z-index: 10;
}

.practice-dashboard-sidebar.practice-dashboard-collapsed {
  width: 60px;
}

.practice-dashboard-sidebar-toggle {
  padding: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  border-bottom: 1px solid #e0e0e0;
  font-size: 12px;
  font-weight: bold;
  color: #333;
}

.practice-dashboard-sidebar-content {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100%;
}

.practice-dashboard-sidebar-items {
  display: flex;
  flex-direction: column;
  gap: 15px;
  padding: 15px 0;
}

.practice-dashboard-sidebar-item {
  display: flex;
  align-items: center;
  padding: 8px 15px;
  cursor: pointer;
  gap: 12px;
  font-size: 12px;
  font-weight: bold;
  color: #555;
  transition: background-color 0.2s ease;
}

.practice-dashboard-sidebar-item:hover {
  background-color: #f0f0f0;
}

.practice-dashboard-sidebar-item.active {
  background-color: #f5f5f5;
  color: #000;
  border-left: 3px solid #b22222;
}

.practice-dashboard-separator {
  height: 1px;
  background-color: #e0e0e0;
  margin-top: auto;
  width: 100%;
}

.practice-dashboard-profile-section {
  display: flex;
  align-items: center;
  padding: 12px;
  gap: 12px;
  font-size: 12px;
  font-weight: bold;
  margin-top: 12px;
  margin-bottom: 12px;
  color: #555;
}

.practice-dashboard-profile-icon {
  width: 24px;
  height: 24px;
  background-color: #e0e0e0;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: bold;
}

.practice-app-container {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background-color: #f9f9f9;
}

.practice-dashboard-main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  position: relative;
}

.practice-dashboard-main-content.collapsed {
  width: calc(100% - 60px);
  margin-left: 0;
}

.practice-dashboard-header {
  height: 60px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 15px;
  border-bottom: 1px solid #e0e0e0;
  background-color: white;
}

.practice-dashboard-left {
  display: flex;
  align-items: center;
}

.practice-dashboard-header-group {
  display: flex;
  align-items: center;
  gap: 16px;
}

.practice-dashboard-logo img {
  height: 40px;
  width: auto;
}

.practice-dashboard-course-name {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.practice-dashboard-user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.practice-dashboard-user-id {
  color: #333;
}

.practice-dashboard-sign-out-btn {
  padding: 8px 16px;
  background-color: #b22222;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
  letter-spacing: 0.5px;
  font-size: 14px;
  text-transform: uppercase;
  transition: opacity 0.2s;
}

.practice-dashboard-sign-out-btn:hover {
  opacity: 0.9;
  background-color: #000;
}

.practice-content-area {
  display: flex;
  flex: 1;
  overflow: hidden;
  height: calc(100vh - 65px);
}

/* Update nav menu styles to match graded assignment */
.practice-nav-menu {
  width: 250px; 
  background: #f3f1f1fc;
  padding: 20px;
  overflow-y: auto;
  height: 100%;
}

.nav-group {
  margin-bottom: 5px;
}

.nav-item {
  padding: 10px;
  cursor: pointer;
  margin-bottom: 5px;
  border-radius: 4px;
  transition: all 0.2s ease;
}

.nav-item.parent {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dropdown-arrow {
  font-size: 12px;
  transition: transform 0.3s ease;
}

.dropdown-arrow.rotated {
  transform: rotate(-180deg);
}

.nav-submenu {
  margin-left: 15px;
}

.nav-subitem {
  padding: 8px 10px;
  cursor: pointer;
  font-size: 0.9em;
  color: #666;
  border-radius: 4px;
  transition: all 0.2s ease;
}

.nav-subitem:hover {
  background: #eee;
}

.nav-subitem.active {
  background: #1a73e8;
  color: white;
}

.practice-assignment-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  height: 100%;
  text-align: left;
  background-color: #fdfafa; 
  border-radius: 8px; 
}

h1 {
  margin-bottom: 20px;
}

.practice-question-box {
  padding: 10px 0;
  margin-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.practice-question-text {
  font-size: 1.1em;
  margin: 8px 0;
  color: #333;
}

.practice-options-container {
  margin-top: 8px;
}

.practice-option {
  display: flex;
  align-items: center;
  margin: 8px 0;
  padding: 4px 0;
  cursor: pointer;
  transition: transform 0.2s;
}

.practice-option:hover {
  transform: translateX(5px);
}

.practice-option input[type="radio"] {
  margin-right: 12px;
}

.practice-option label {
  cursor: pointer;
  flex: 1;
}

.practice-button-container {
  display: flex;
  justify-content: flex-start;
  margin-top: 20px;
  gap: 15px;  /* Adds space between buttons */
  padding-left: 20px;  /* Adds left padding to container */
}

.practice-btn {
  padding: 12px 30px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-weight: bold;
  color: white;
  background: #1a73e8;
  min-width: 150px;  /* Reduced from 200px for better spacing */
  transition: all 0.2s ease;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
}

.practice-btn:hover {
  background: #1557b0;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

/* Add the correct header style */
.assignment-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 20px;
  width: 100%;
  text-align: center;
  padding: 20px 0;
  border-bottom: 1px solid #eee;
}

.assignment-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #333;
  text-transform: uppercase;
}

.practice-section-toggle {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.practice-toggle-btn {
  padding: 8px 16px;
  border: 1px solid #ddd;
  background-color: #f8f8f8;
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 4px;
}

.practice-toggle-btn.active {
  background-color: #1a73e8;
  color: white;
  border-color: #1a73e8;
}

.loading-state,
.error-state {
  text-align: center;
  padding: 2rem;
  font-size: 1.2rem;
  color: #666;
}

.error-state {
  color: #b22222;
}

.score-display {
  display: none; /* Hide the old modal score display */
}

.score-container {
  margin: 30px 0;
  display: flex;
  justify-content: center;
  animation: fadeIn 0.5s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.score-card {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  text-align: center;
  width: 100%;
  max-width: 500px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  border: 1px solid #e0e0e0;
}

/* Make buttons stand out more */
.practice-btn {
  padding: 12px 30px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-weight: bold;
  color: white;
  background: #1a73e8;
  min-width: 150px;
  transition: all 0.2s ease;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
}

.practice-btn:hover {
  background: #1557b0;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.answers-review {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(60px, 1fr));
  gap: 10px;
  margin: 2rem 0;
}

.answer-item {
  padding: 8px;
  border-radius: 6px;
  font-size: 0.9rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.answer-item.correct {
  background: #e6f4ea;
  color: #1e8e3e;
}

.answer-item.incorrect {
  background: #fce8e6;
  color: #d93025;
}

.status-icon {
  font-size: 1.2rem;
}

.feedback-container {
  margin-top: 40px;
  padding: 25px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.feedback-container h2 {
  color: #333;
  text-align: center;
  margin-bottom: 25px;
  font-size: 1.5em;
  border-bottom: 2px solid #1a73e8;
  padding-bottom: 10px;
}

.loading-feedback {
  text-align: center;
  padding: 30px;
  color: #666;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.loading-spinner {
  border: 4px solid rgba(0, 0, 0, 0.1);
  border-radius: 50%;
  border-top: 4px solid #1a73e8;
  width: 40px;
  height: 40px;
  animation: spin 2s linear infinite;
  margin-bottom: 15px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-progress-bar {
  width: 100%;
  max-width: 400px;
  height: 8px;
  background-color: #f5f5f5;
  border-radius: 4px;
  margin: 15px 0;
  overflow: hidden;
}

.loading-progress {
  height: 100%;
  background-color: #1a73e8;
  border-radius: 4px;
  transition: width 0.5s ease;
}

.loading-tip {
  font-size: 0.9rem;
  color: #888;
  margin-top: 10px;
}

.retry-btn {
  margin-top: 20px;
  padding: 10px 24px;
  background-color: #e8f0fe;
  border: 1px solid #1a73e8;
  border-radius: 4px;
  font-size: 14px;
  font-weight: bold;
  color: #1a73e8;
  cursor: pointer;
  transition: all 0.2s ease;
}

.retry-btn:hover {
  background-color: #d2e3fc;
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
}

.feedback-item {
  margin-bottom: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #1a73e8;
}

.feedback-item h3 {
  color: #1a73e8;
  margin-bottom: 15px;
}

.feedback-content {
  margin-top: 10px;
  text-align: left;
}

.practice-questions-section {
  margin-top: 16px;
}

.practice-question {
  margin: 10px 0;
  padding: 5px 0;
}

.question-number {
  font-weight: bold;
  margin-right: 5px;
}

.answer-actions {
  margin-top: 15px;
}

.view-answer-btn, .hide-answer-btn {
  background-color: #4CAF50;
  color: white;
  border: none;
  padding: 8px 16px;
  text-align: center;
  text-decoration: none;
  display: inline-block;
  font-size: 14px;
  margin: 4px 2px;
  cursor: pointer;
  border-radius: 4px;
  transition: 0.3s;
}

.view-answer-btn:hover, .hide-answer-btn:hover {
  background-color: #45a049;
}

.hide-answer-btn {
  background-color: #f44336;
}

.hide-answer-btn:hover {
  background-color: #d32f2f;
}

.answers-section {
  margin-top: 15px;
  padding: 15px;
  background-color: #f9f9f9;
  border-left: 4px solid #4CAF50;
  border-radius: 4px;
}

.answers-content {
  margin-top: 10px;
}

.answer-item {
  margin: 8px 0;
}

.answer-number {
  font-weight: bold;
  margin-right: 5px;
}

.practice-btn:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}

.back-button {
  padding: 10px;
  margin-bottom: 15px;
  cursor: pointer;
  color: #1a73e8;
  font-weight: bold;
  display: flex;
  align-items: center;
  border-radius: 4px;
  transition: background-color 0.2s ease;
}

.back-button:hover {
  background-color: #f0f0f0;
}

.back-button span {
  margin-left: 5px;
}

.question-section {
  margin-bottom: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.question-text {
  font-weight: 500;
  color: #333;
  margin-bottom: 15px;
}

.answers-comparison {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.correct-answer, .student-answer {
  padding: 12px;
  border-radius: 6px;
}

.correct-answer {
  background: #e6f4ea;
  border-left: 4px solid #1e8e3e;
}

.student-answer {
  background: #f3f4f6;
  border-left: 4px solid #1a73e8;
}
</style>
