<template>
  <div class="graded-app-container">
        <!-- Sidebar -->
        <div :class="['std-dashboard-sidebar', { 'std-dashboard-collapsed': isSidebarCollapsed }]">
      <div class="std-dashboard-sidebar-toggle" @click="toggleSidebar">
        <span>{{ isSidebarCollapsed ? '→' : 'CLOSE' }}</span>
      </div>
      
      <div class="std-dashboard-sidebar-content">
        <div class="std-dashboard-sidebar-items">
          

          <router-link to="/student/CourseDashboard" class="std-dashboard-sidebar-item">
            <img src="@/assets/house.svg" alt="Dashboard" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">DASHBOARD</span>
          </router-link>
          
          <router-link to="/student/ChatBot" class="std-dashboard-sidebar-item">
            <img src="@/assets/ai-assistant.svg" alt="AI Assistant" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">AI ASSISTANT</span>
          </router-link>
          
          <router-link to="/student/SupportTicket" class="std-dashboard-sidebar-item">
            <img src="@/assets/ticket.svg" alt="Support" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">SUPPORT</span>
          </router-link>
        </div>
        
        <div class="std-dashboard-separator"></div>
        
        <div class="std-dashboard-profile-section">
          <div class="std-dashboard-profile-icon">
            <span>A</span>
          </div>
          <span v-if="!isSidebarCollapsed">MY PROFILE</span>
        </div>
      </div>
    </div>

    <div :class="['std-dashboard-main-content', { 'collapsed': isSidebarCollapsed }]">
      <!-- Header -->
      <div class="std-dashboard-header">
        <div class="std-dashboard-left">
          <div class="std-dashboard-header-group">
            <div class="std-dashboard-logo">
              <img src="@/assets/header-logo.png" alt="Acedemy" />
            </div>
            <div class="std-dashboard-course-name">{{ courseName || 'LOADING COURSE...' }}</div>
          </div>
        </div>
        <div class="std-dashboard-user-info">
          <span class="std-dashboard-user-id">{{ username || '2XFXXXXXX' }}</span>
          <button class="std-dashboard-sign-out-btn" @click="signOut">SIGN OUT</button>
        </div>
      </div>

      <div class="graded-content-area">
        <div class="graded-nav-menu">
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
              <div :class="['nav-subitem', { active: currentSection === 'week1_graded' }]" @click="currentSection = 'week1_graded'">Graded Assignment</div>
            </div>
          </div>
        </div>
        
        <div class="graded-assignment-content">
          <div class="assignment-header">
            <h1 v-if="currentSection === 'week1_graded'">WEEK 1 - GRADED ASSIGNMENT</h1>
          </div>
          
          <div class="questions-container" v-if="currentSection === 'week1_graded'">
            <div v-if="loading" class="loading-state">
              Loading questions...
            </div>
            <div v-else-if="error" class="error-state">
              {{ error }}
            </div>
            <div v-if="showScore" class="score-display">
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
                <button class="btn review-btn" @click="showScore = false">Review Answers</button>
              </div>
            </div>
            <div v-else>
              <div v-for="(question, qIndex) in questions" :key="question.id" class="question-box">
                <h3>Question {{ qIndex + 1 }}</h3>
                <p class="question-text">{{ question.text }}</p>
                
                <div class="options-container">
                  <div v-for="(option, oIndex) in question.options" :key="oIndex" class="option">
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
            
            <div class="button-container" v-if="!showScore">
              <button class="btn" @click="submitAssignment" :disabled="submitting">
                {{ submitting ? 'Submitting...' : 'Submit Assignment' }}
              </button>
            </div>
          </div>

          <div class="introduction-content" v-if="currentSection === 'introduction'">
            <h2>Java Programming: Week 1 Introduction</h2>
            <p>Welcome to the fundamentals of Java programming! This week, we'll cover basic concepts including Java syntax, data types, and core programming principles.</p>
            <ul>
              <li>Understanding Java's object-oriented nature</li>
              <li>Basic syntax and structure of Java programs</li>
              <li>Introduction to classes, objects, and methods</li>
            </ul>
          </div>

          <div class="button-container">
            <button class="btn" @click="submitAssignment" v-if="currentSection === 'week1'">
              Submit Assignment
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'GradedAssignment',
  props: {
    courseId: {
      type: [String, Number],
      required: false,
      default: null
    }
  },
  data() {
    return {
      isSidebarCollapsed: true, 
      currentSection: 'week1_graded', 
      questions: [], 
      loading: false,
      error: null,
      expandedWeeks: {
        week1: true,
        week2: false
      },
      showScore: false,
      score: 0,
      totalQuestions: 0,
      scoreMessage: '',
      courseName: '',
      username: '',
      user_id: localStorage.getItem('user_id') || null,
      submitting: false,
      week_id: null, // Added to store week_id from backend
      previouslySubmitted: false,
      currentCourseId: null // Add this new data property
    };
  },
  computed: {
    scorePercentage() {
      return ((this.score / this.totalQuestions) * 100).toFixed(0);
    }
  },
  created() {
    // Check localStorage for saved state
    const savedState = localStorage.getItem('sidebarCollapsed');
    if (savedState !== null) {
      this.isSidebarCollapsed = JSON.parse(savedState);
    }
    
    // Get course ID from props, route, or localStorage
    this.currentCourseId = this.courseId || 
                          (this.$route.params.courseId) || 
                          localStorage.getItem('courseId');
    
    if (this.currentCourseId) {
      localStorage.setItem('courseId', this.currentCourseId);
    } else {
      console.warn('No course ID available, some features may be limited');
    }
    
    // Get course name and username from localStorage
    this.courseName = localStorage.getItem('courseName') || 'LOADING COURSE...';
    this.username = localStorage.getItem('username') || '2XFXXXXXX';
    
    this.fetchMCQQuestions();
    this.getCourseDetails();

    // Check localStorage for previous submissions
    if (this.week_id) {
      const wasSubmitted = localStorage.getItem(`week${this.week_id}_submitted`) === 'true';
      if (wasSubmitted) {
        this.previouslySubmitted = true;
        this.showScore = true;
        this.score = parseInt(localStorage.getItem(`week${this.week_id}_score`) || '0');
        this.totalQuestions = this.questions.length;
        const percentage = (this.score / this.totalQuestions) * 100;
        if (percentage === 100) {
          this.scoreMessage = 'Perfect! Excellent work!';
        } else if (percentage >= 80) {
          this.scoreMessage = 'Great job! Keep it up!';
        } else if (percentage >= 60) {
          this.scoreMessage = 'Good effort! Room for improvement.';
        } else {
          this.scoreMessage = 'Keep practicing! You can do better.';
        }
      }
    }

    // Check localStorage for previous submissions
    const currentWeek = this.currentSection.match(/week(\d+)/i);
    if (currentWeek && currentWeek[1]) {
      const weekId = parseInt(currentWeek[1]);
      const wasSubmitted = localStorage.getItem(`week${weekId}_submitted`) === 'true';
      if (wasSubmitted) {
        this.previouslySubmitted = true;
        this.showScore = true;
        this.score = parseInt(localStorage.getItem(`week${weekId}_score`) || '0');
        this.totalQuestions = this.questions.length;
        const percentage = (this.score / this.totalQuestions) * 100;
        if (percentage === 100) {
          this.scoreMessage = 'Perfect! Excellent work!';
        } else if (percentage >= 80) {
          this.scoreMessage = 'Great job! Keep it up!';
        } else if (percentage >= 60) {
          this.scoreMessage = 'Good effort! Room for improvement.';
        } else {
          this.scoreMessage = 'Keep practicing! You can do better.';
        }
      }
    }
  },
  methods: {
    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed;
      localStorage.setItem('sidebarCollapsed', JSON.stringify(this.isSidebarCollapsed));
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
        
        console.log(`Fetching graded MCQ questions for week ${weekId}`);
        
        const response = await axios.get(
          `${this.$baseUrl}/api/mcq-questions/week/${weekId}`,
          { 
            params: { 
              courseId: this.currentCourseId,
              assignmentType: 'ga'
            }
          }
        );
        
        if (response.data && Array.isArray(response.data)) {
          const gradedQuestions = response.data.filter(q => q.assignment_type === 'ga');
          
          this.questions = gradedQuestions.map(q => ({
            id: q.id,
            text: q.question,
            mcq_options: q.mcq_options || [], // Store full option objects
            options: q.mcq_options ? q.mcq_options.map(opt => opt.option) : [],
            selectedOption: null,
            correctOption: q.correct_option,
            week_id: q.week_id,
            lecture_id: q.lecture_id
          }));

          console.log('Processed questions:', this.questions);
          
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

      // Add confirmation dialog
      const confirmed = confirm('Are you sure you want to submit your assignment? You cannot change your answers after submission.');
      if (!confirmed) {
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
            assignment_type: 'ga'
          };
        });

        console.log('Submitting responses:', responses);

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
        if (percentage === 100) {
          this.scoreMessage = 'Perfect! Excellent work!';
        } else if (percentage >= 80) {
          this.scoreMessage = 'Great job! Keep it up!';
        } else if (percentage >= 60) {
          this.scoreMessage = 'Good effort! Room for improvement.';
        } else {
          this.scoreMessage = 'Keep practicing! You can do better.';
        }

        this.showScore = true;

        // After successful submission, save to localStorage
        this.saveResponsesToStorage();

      } catch (err) {
        console.error('Error submitting assignment:', err);
        alert('Failed to submit assignment. Please try again.');
      } finally {
        this.submitting = false;
      }
    },
    async fetchUserResponses() {
      if (!this.week_id || !this.user_id) {
        console.log('Cannot fetch responses: Missing week_id or user_id');
        return;
      }
      
      try {
        const response = await axios.get(`${this.$baseUrl}/api/responses/${this.week_id}`);
        
        console.log(`Fetching responses for week ${this.week_id}`);
        
        if (response.data && response.data.questions && Array.isArray(response.data.questions)) {
          let userHasResponses = false;
          const userId = parseInt(this.user_id);
          this.score = 0;
          
          for (const question of response.data.questions) {
            if (question.student_responses) {
              // Check for both graded and practice responses
              const userResponse = question.student_responses.find(r => 
                r.user_id === userId && 
                (r.assignment_type === 'ga' || r.assignment_type === 'pa')
              );
              
              if (userResponse) {
                userHasResponses = true;
                
                const matchingQuestion = this.questions.find(q => q.id === question.question_id);
                if (matchingQuestion) {
                  matchingQuestion.selectedOption = userResponse.selected_option_id;
                  matchingQuestion.isCorrect = userResponse.selected_option_id === question.correct_option_id;
                  if (matchingQuestion.isCorrect) {
                    this.score++;
                  }
                }
              }
            }
          }
          
          if (userHasResponses) {
            console.log('Found previous submissions for this user');
            this.previouslySubmitted = true;
            this.totalQuestions = this.questions.length;
            
            // Set score message and save to localStorage
            const percentage = (this.score / this.totalQuestions) * 100;
            if (percentage === 100) {
              this.scoreMessage = 'Perfect! Excellent work!';
            } else if (percentage >= 80) {
              this.scoreMessage = 'Great job! Keep it up!';
            } else if (percentage >= 60) {
              this.scoreMessage = 'Good effort! Room for improvement.';
            } else {
              this.scoreMessage = 'Keep practicing! You can do better.';
            }
            
            // Store submission state in localStorage
            localStorage.setItem(`week${this.week_id}_submitted`, 'true');
            localStorage.setItem(`week${this.week_id}_score`, this.score.toString());
            
            // Show score if previously submitted
            this.showScore = true;
          }
        }
      } catch (err) {
        if (err.response && err.response.status === 404) {
          console.log('No responses found for this week');
        } else {
          console.error('Error fetching user responses:', err);
        }
      }
    },
    toggleWeek(week) {
      this.expandedWeeks[week] = !this.expandedWeeks[week];
    },
    async getCourseDetails() {
      try {
        if (this.currentCourseId) {
          const response = await axios.get(`${this.$baseUrl}/api/courses/${this.currentCourseId}`);
          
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
        } else {
          console.warn('No course ID available for fetching details');
        }
      } catch (err) {
        console.error('Error fetching course details:', err);
      }
    },
    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    },
    // Add this new method
    goBack() {
      this.$router.push('/student/CourseContent');
    },
    saveResponsesToStorage() {
      const storageKey = `ga_responses_${this.courseId}_week${this.week_id}`;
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
      const storageKey = `ga_responses_${this.courseId}_week${this.week_id}`;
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
          if (percentage === 100) {
            this.scoreMessage = 'Perfect! Excellent work!';
          } else if (percentage >= 80) {
            this.scoreMessage = 'Great job! Keep it up!';
          } else if (percentage >= 60) {
            this.scoreMessage = 'Good effort! Room for improvement.';
          } else {
            this.scoreMessage = 'Keep practicing! You can do better.';
          }
        } catch (err) {
          console.error('Error loading saved responses:', err);
        }
      }
    },
  },
  watch: {
    currentSection(newSection) {
      // If the section changes to a graded assignment section, fetch new questions
      if (newSection.includes('graded')) {
        this.fetchMCQQuestions();
      }
    }
  },
  mounted() {
    this.isSidebarCollapsed = JSON.parse(localStorage.getItem('sidebarCollapsed')) || false;
    this.fetchMCQQuestions();
    this.getCourseDetails();
  },
};
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: 'Arial', sans-serif;
}

.std-dashboard-sidebar {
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

.std-dashboard-sidebar.std-dashboard-collapsed {
  width: 60px;
}

.std-dashboard-sidebar-toggle {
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

.std-dashboard-sidebar-content {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100%;
}

.std-dashboard-sidebar-items {
  display: flex;
  flex-direction: column;
  gap: 15px;
  padding: 15px 0;
}

.std-dashboard-sidebar-item {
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

.std-dashboard-sidebar-item:hover {
  background-color: #f0f0f0;
}

.std-dashboard-sidebar-item.active {
  background-color: #f5f5f5;
  color: #000;
  border-left: 3px solid #b22222;
}

.std-dashboard-separator {
  height: 1px;
  background-color: #e0e0e0;
  margin-top: auto;
  width: 100%;
}

.std-dashboard-profile-section {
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

.std-dashboard-profile-icon {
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

.graded-app-container {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background-color: #f9f9f9;
}

/* Main Content Styles */
.std-dashboard-main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  position: relative;
}

.std-dashboard-main-content.collapsed {
  width: calc(100% - 60px);  /* Adjust width when sidebar is collapsed */
  margin-left: 0;  /* Ensure no margin when collapsed */
}

.std-dashboard-header {
  height: 60px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 15px;
  border-bottom: 1px solid #e0e0e0;
  background-color: white;
}

.std-dashboard-left {
  display: flex;
  align-items: center;
}

.std-dashboard-header-group {
  display: flex;
  align-items: center;
  gap: 16px;
}


.std-dashboard-logo img {
  height: 40px;
  width: auto;
}

.std-dashboard-course-name {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.std-dashboard-user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.std-dashboard-user-id {
  color: #333;
}

.std-dashboard-sign-out-btn {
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

.std-dashboard-sign-out-btn:hover {
  opacity: 0.9;
  background-color: #000;
}

.graded-content-area {
  display: flex;
  flex: 1;
  overflow: hidden;
  height: calc(100vh - 65px);
}

.graded-nav-menu {
  width: 250px; 
  background: #f3f1f1fc;
  padding: 20px;
  overflow-y: auto;
  height: 100%;
}

.nav-item {
  padding: 10px;
  cursor: pointer;
  margin-bottom: 5px;
  border-radius: 4px;
  transition: all 0.2s ease;
}

.nav-item:hover {
  background: #eee;
}

.nav-item.active {
  background: #1a73e8;
  color: white;
  font-weight: bold;
}

.graded-assignment-content {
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

.question-box {
  padding: 10px 0;
  margin-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.question-text {
  font-size: 1.1em;
  margin: 8px 0;
  color: #333;
}

.options-container {
  margin-top: 8px;
}

.option {
  display: flex;
  align-items: center;
  margin: 8px 0;
  padding: 4px 0;
  cursor: pointer;
  transition: transform 0.2s;
}

.option:hover {
  transform: translateX(5px);
}

.option input[type="radio"] {
  margin-right: 12px;
}

.option label {
  cursor: pointer;
  flex: 1;
}

.button-container {
  display: flex;
  justify-content: flex-start;
  margin-top: 20px;
}

.btn {
  padding: 12px 30px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-weight: bold;
  color: white;
  background: #1a73e8;
  min-width: 200px;
  transition: background-color 0.2s;
}

.btn:hover {
  background: #1557b0;
}

.btn:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}
/* New styles for section toggle */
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

/* Remove or comment out old section toggle styles if they exist */
/* .section-toggle {
  display: flex;
  gap: 10px;
  margin-top: 10px;
} */

.introduction-content {
  padding: 20px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.introduction-content h2 {
  margin-bottom: 15px;
  color: #333;
}

.introduction-content ul {
  padding-left: 20px;
  margin-top: 10px;
}

.introduction-content li {
  margin-bottom: 8px;
  color: #666;
}

/* Remove margin between sidebar and main content */
.global-main-content {
  margin-left: 0;
}

.global-main-content.collapsed {
  margin-left: 0;
}

.nav-group {
  margin-bottom: 5px;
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
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.score-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  text-align: center;
  max-width: 500px;
  width: 90%;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
  animation: slideIn 0.5s ease-out;
}

@keyframes slideIn {
  from {
    transform: translateY(-20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.score-number {
  font-size: 3rem;
  font-weight: bold;
  color: #1a73e8;
  margin: 1rem 0;
}

.score-percentage {
  font-size: 2rem;
  color: #333;
  margin-bottom: 1rem;
}

.score-message {
  color: #666;
  margin-bottom: 2rem;
  font-size: 1.2rem;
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

.review-btn {
  margin-top: 1rem;
  background: #1a73e8;
  color: white;
}

.review-btn:hover {
  background: #1557b0;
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
</style>