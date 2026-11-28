<template>
  <div class="container">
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
          
          <!-- Week with dropdown -->
          <div class="nav-group">
            <div class="nav-item parent" @click="toggleWeek('week1')">
              <span>Week {{ weekId || 1 }}</span>
              <span class="dropdown-arrow" :class="{ 'rotated': expandedWeeks.week1 }">▼</span>
            </div>
            <div class="nav-submenu" v-show="expandedWeeks.week1">
              <div :class="['nav-subitem', { active: true }]">Programming Assignment</div>
            </div>
          </div>
        </div>

        <div class="programming-content">
          <div class="assignment-header">
            <h1>WEEK {{ weekId || 1 }} - PROGRAMMING ASSIGNMENT</h1>
            <div class="header-line"></div>
          </div>
          
          <div class="problem-container">
            <div class="problem-statement">
              <h2 v-if="question">1. {{ question.question || 'Coding Question' }}</h2>
              <div v-if="questionLoading">Loading question...</div>
              <div v-if="questionError" class="error-message">{{ questionError }}</div>
              
              <div class="example" v-if="testCases.public.length > 0">
                <p><strong>Example:</strong></p>
                <p>Input: {{ testCases.public[0].input }}</p>
                <p>Output: {{ testCases.public[0].expected }}</p>
              </div>
            </div>
          </div>
          
          <div class="editor-content">
            <div class="editor-tabs">
              <div class="tab active">Python</div>
            </div>
            <div class="editor-container">
              <div class="line-numbers">
                <div v-for="n in code.split('\n').length" :key="n" class="line-number">
                  {{ n }}
                </div>
              </div>
              <textarea
                v-model="code"
                class="code-area"
                placeholder="Write your code here..."
                @scroll="syncScroll"
                ref="codeArea"
                spellcheck="false"
              ></textarea>
            </div>
            <div class="button-container">
              <button class="btn" @click="testCode" :disabled="loading">
                {{ loading ? 'Running...' : 'Test' }}
              </button>
              <button class="btn" @click="submitCode" :disabled="loading">
                {{ loading ? 'Running...' : 'Submit' }}
              </button>
            </div>
            <div v-if="output" class="output-area">
              <h3>Output:</h3>
              <pre>{{ output }}</pre>
              <div v-if="testCases.public.length > 0" class="test-cases">
                <h4>Public Test Cases ({{testCases.public.filter(tc => tc.passed).length}}/{{testCases.public.length}})</h4>
                <table class="test-case-table">
                  <thead>
                    <tr>
                      <th>Input</th>
                      <th>Expected</th>
                      <th>Result</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(testCase) in testCases.public" :key="'public-'+testCase.id" :class="{ 'test-passed': testCase.passed, 'test-failed': !testCase.passed }">
                      <td>{{ testCase.input }}</td>
                      <td>{{ testCase.expected }}</td>
                      <td>{{ testCase.result || '-' }}</td>
                      <td><span :class="testCase.passed ? 'status-pass' : 'status-fail'">{{ testCase.passed ? '✓' : '✗' }}</span></td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div v-if="testCases.private.length > 0" class="test-cases">
                <h4>Private Test Cases ({{testCases.private.filter(tc => tc.passed).length}}/{{testCases.private.length}})</h4>
                <!-- Don't show actual private test cases, only the summary -->
              </div>
            </div>
            <div class="ai-tips">
              <div class="ai-tips-header" @click="toggleTips">
                <h3>AI Generated Tips</h3>
                <span class="dropdown-arrow" :class="{ 'rotated': showTips }">▼</span>
              </div>
              <div class="tips-content" v-show="showTips">
                <div v-if="tipsLoading" class="loading-spinner">Loading tips...</div>
                <div v-else-if="tips.length > 0">
                  <div v-for="(tip, index) in tips" :key="index" class="tip" v-html="formatTip(tip)"></div>
                </div>
                <div v-else class="tip">Click "Get AI Tips" to receive feedback on your code.</div>
                <button class="btn tips-btn" @click="getCodeTips" :disabled="tipsLoading">
                  {{ tipsLoading ? 'Loading...' : 'Get AI Tips' }}
                </button>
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
import { marked } from 'marked';
export default {
  name: 'ProgrammingEditor',
  props: {
    weekId: {
      type: [String, Number],
      default: 1
    }
  },
  data() {
    return {
      isSidebarCollapsed: false, // Changed default to false
      courseName: localStorage.getItem('courseName') || '',
      username: localStorage.getItem('username') || '',
      expandedWeeks: {
        week1: true
      },
      showTips: false,
      code: `def solution(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True`,
      output: '',
      testResult: '',
      tips: [],
      tipsLoading: false,
      loading: false,
      currentQuestionId: null,
      testCases: {
        public: [],
        private: []
      },
      question: null,
      questionLoading: true,
      questionError: null,
      baseUrl: 'http://localhost:8000' // or your actual API base URL
    }
  },
  methods: {
    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed;
      localStorage.setItem('sidebarCollapsed', JSON.stringify(this.isSidebarCollapsed));
    },
    navigateTo(route) {
      this.$router.push(route);
    },
    async fetchQuestion() {
      this.questionLoading = true;
      this.questionError = '';
      try {
        const response = await axios.get(`${this.baseUrl}/api/coding-questions/${this.weekId}`);
        if (response.data && response.data.length > 0) {
          this.question = response.data[0];
          this.currentQuestionId = this.question.id;
          
          // Initialize test cases
          this.testCases = {
            public: [],
            private: []
          };
          
          // Extract public test cases (first 2 for demo purposes)
          if (this.question.test_cases && this.question.test_cases.length > 0) {
            const publicTestCases = this.question.test_cases.slice(0, 2);
            this.testCases.public = publicTestCases.map(tc => ({
              id: tc.id,
              input: tc.sample_input,
              expected: tc.sample_output,
              result: '',
              passed: null
            }));
          }
        } else {
          this.questionError = 'No questions found for this week';
        }
      } catch (error) {
        console.error('Error fetching question:', error);
        this.questionError = `Error fetching question: ${error.message || 'Unknown error'}`;
      } finally {
        this.questionLoading = false;
      }
    },
    
    async runCode(isSubmit = false) {
      this.output = 'Running your code...';
      this.loading = true;
      try {
        const response = await axios.post(`${this.baseUrl}/api/evaluate-code`, {
          code: this.code,
          questionId: this.currentQuestionId,
          testOnly: !isSubmit
        });
        
        this.output = response.data.output || 'Code executed successfully.';
        
        // Update test case results
        if (response.data.testCases && response.data.testCases.public) {
          this.testCases.public = response.data.testCases.public.map((result, index) => {
            return {
              ...this.testCases.public[index],
              result: result.result,
              passed: result.passed
            };
          });
        }
        
        // Update private test cases if this is a submission
        if (isSubmit && response.data.testCases && response.data.testCases.private) {
          this.testCases.private = response.data.testCases.private.map(result => ({
            id: result.id || Math.random(),
            input: isSubmit ? result.input : '**hidden**',
            expected: isSubmit ? result.expected : '**hidden**',
            result: result.result,
            passed: result.passed
          }));
        }
        
        // If all tests pass, show success message
        const allPublicPass = this.testCases.public.every(tc => tc.passed);
        const allPrivatePass = this.testCases.private.every(tc => tc.passed);
        
        if (isSubmit && allPublicPass && allPrivatePass && this.testCases.private.length > 0) {
          this.output = 'All tests passed! Congratulations!';
        }
        
      } catch (error) {
        console.error('Error running code:', error);
        this.output = `Error: ${error.response?.data?.detail || error.message || 'Failed to execute code'}`;
      } finally {
        this.loading = false;
      }
    },
    
    async testCode() {
      await this.runCode(false);
    },
    
    async submitCode() {
      await this.runCode(true);
    },
    
    async getCodeTips() {
    this.tipsLoading = true;
    this.tips = [];
    try {
      const response = await axios.post(`${this.baseUrl}/api/ai/code-tips`, {
        code: this.code,
        questionId: this.currentQuestionId,
      });

      if (response.data && response.data.tips) {
        this.tips = response.data.tips;
      }
    } catch (error) {
      console.error('Error getting code tips:', error);
      this.tips = [`Error getting tips: ${error.message || 'Unknown error'}`];
    } finally {
      this.tipsLoading = false;
    }

    this.showTips = true;
  },
    syncScroll(e) {
      const lineNumbers = e.target.parentElement.querySelector('.line-numbers');
      lineNumbers.scrollTop = e.target.scrollTop;
    },
    toggleTips() {
      this.showTips = !this.showTips;
    },
    signOut() {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      this.$router.push('/');
    },
    goBack() {
      this.$router.push('/student/CourseContent');
    },
    toggleWeek(week) {
      this.$set(this.expandedWeeks, week, !this.expandedWeeks[week]);
    },
    formatTip(tip) {
    // Use marked to parse the Markdown content
    return marked(tip);
  },
  },
  created() {
    const savedState = localStorage.getItem('sidebarCollapsed');
    if (savedState !== null) {
      this.isSidebarCollapsed = JSON.parse(savedState);
    }
    // Fetch the question when the component is created
    this.fetchQuestion();
  }
}
</script>

<style scoped>
.markdown-content {
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.5;
  color: #e2e8f0;
  padding-left: 10px;
}

.markdown-content h1,
.markdown-content h2,
.markdown-content h3 {
  color: #10b981;
  margin-top: 10px;
  margin-bottom: 10px;
}

.markdown-content p {
  margin: 8px 0;
}

.markdown-content code {
  background-color: #27272a;
  color: #f3f4f6;
  padding: 2px 4px;
  border-radius: 4px;
  font-size: 13px;
}

.markdown-content pre {
  background-color: #27272a;
  color: #f3f4f6;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}

.markdown-content a {
  color: #1a73e8;
  text-decoration: none;
}

.markdown-content a:hover {
  text-decoration: underline;
}

.markdown-content ul {
  padding-left: 20px;
}

.markdown-content li {
  margin-bottom: 5px;
}
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: Arial, sans-serif;
  scroll-behavior: smooth;
}

.container {
  display: flex;
  height: 100vh;
  background: #fff;
  overflow: hidden;
  gap: 0; /* Remove any gap between flex items */
}

.practice-dashboard-sidebar {
  width: 180px; /* Changed from 60px to match PracticeAssignment */
  height: 100vh;
  background-color: white;
  border-right: 1px solid #e0e0e0;
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.05);
  z-index: 10;
  flex-shrink: 0; /* Prevent sidebar from shrinking */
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
  position: relative;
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

.practice-dashboard-main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  position: relative;
  margin-left: 0; /* Remove the left margin */
  transition: margin-left 0.3s ease;
  width: calc(100% - 180px); /* Changed from 60px to match expanded sidebar */
}

.practice-dashboard-main-content.collapsed {
  margin-left: 0;
  width: calc(100% - 60px);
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
  height: calc(100vh - 64px);
}

.practice-nav-menu {
  width: 250px; 
  background: #f3f1f1fc;
  padding: 20px;
  overflow-y: auto;
  height: 100%;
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
  transform: translateX(-5px);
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

.dropdown-arrow {
  transform: rotate(0deg);
  transition: transform 0.3s;
}

.dropdown-arrow.rotated {
  transform: rotate(180deg);
}

.practice-assignment-content {
  flex: 1;
  padding: 1rem;
  overflow-y: auto;
}

.programming-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
  background-color: #fff;
}

.assignment-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 30px;
  width: 100%;
  text-align: center;
  padding: 20px 0;
  border-bottom: none;
}

.assignment-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #333;
  text-transform: uppercase;
}

.header-line {
  width: 100%;
  height: 2px;
  background: #eee;
  margin-top: 5px;
}

.problem-container {
  width: 100%;
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
}

.problem-statement {
  max-width: 700px;
  text-align: center;
  background: transparent;
  padding: 0 20px;
}

.problem-statement h2 {
  margin-bottom: 20px;
  color: #333;
  font-size: 18px;
  font-weight: normal;
}

.problem-statement .example {
  background: #f8f9fa;
  padding: 15px 25px;
  border-radius: 6px;
  margin: 20px auto;
  border: 1px solid #e9ecef;
  width: fit-content;
  min-width: 200px;
}

.problem-statement .example p {
  margin-bottom: 8px;
  color: #333;
}

.problem-statement .example strong {
  color: #1a73e8;
  display: block;
  margin-bottom: 10px;
}

.editor-content {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  width: 100%;
  max-width: 800px;
  height: auto;
  min-height: fit-content;
}

.editor-tabs {
  display: flex;
  gap: 2px;
  background: #252526;
  padding: 0 4px;
  border-radius: 4px 4px 0 0;
}

.tab {
  padding: 8px 16px;
  background: #2d2d2d;
  color: #969696;
  cursor: pointer;
  border-radius: 4px 4px 0 0;
  font-size: 13px;
}

.tab.active {
  background: #1e1e1e;
  color: #d4d4d4;
}

.editor-container {
  display: flex;
  height: 400px; /* Fixed height for editor */
  background: #1e1e1e;
  border: 1px solid #444;
  border-top: none;
  border-radius: 0 0 4px 4px;
  margin-top: -20px;
}

.line-numbers {
  padding: 0 10px;
  background: #1e1e1e;
  color: #858585;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.5;
  text-align: right;
  user-select: none;
  overflow-y: hidden;
  min-width: 45px;
  border-right: 1px solid #444;
  display: flex;
  flex-direction: column;
}

.line-number {
  height: 21px; /* Matches the line-height of the code area */
  padding-top: 3px;
}

.code-area {
  flex: 1;
  padding: 0 15px;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.5;
  border: none;
  border-radius: 0 0 4px 4px;
  resize: none;
  background: #1e1e1e;
  color: #d4d4d4;
  white-space: pre;
  overflow-wrap: normal;
  overflow-x: auto;
}

/* Syntax highlighting */
.code-area ::selection {
  background: #264f78;
}

.code-area:focus {
  outline: none;
  border-color: #007acc;
}

.button-container {
  display: flex;
  gap: 10px;
  justify-content: flex-start;
}

.btn {
  padding: 12px 30px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-weight: bold;
  color: white;
  background: #1a73e8;
  transition: background-color 0.2s;
  min-width: 120px;
  text-align: center;
}

.btn:first-child {
  background: #000000;
}

.btn:first-child:hover {
  background: #333333;
}

.btn:last-child:hover {
  background: #1557b0;
}

.output-area {
  padding: 15px;
  background: #1e1e1e;
  border: 1px solid #444;
  border-radius: 4px;
  max-height: 200px;
  overflow-y: auto;
  color: #d4d4d4;
  width: 100%;
}

.output-area h3 {
  margin-bottom: 10px;
  color: #d4d4d4;
}

.output-area pre {
  font-family: 'Courier New', monospace;
  white-space: pre-wrap;
  word-wrap: break-word;
  color: #d4d4d4;
}

.test-cases {
  margin-top: 20px;
  background-color: #18181b;
  border-radius: 8px;
  padding: 15px;
}

.test-cases h4 {
  color: #d1d5db;
  margin-top: 0;
  margin-bottom: 15px;
}

.test-case-table {
  width: 100%;
  border-collapse: collapse;
  border-radius: 4px;
  overflow: hidden;
}

.test-case-table th {
  background-color: #27272a;
  color: #f3f4f6;
  text-align: left;
  padding: 10px 15px;
}

.test-case-table td {
  padding: 10px 15px;
  border-top: 1px solid #374151;
}

.test-passed {
  background-color: rgba(16, 185, 129, 0.1);
}

.test-failed {
  background-color: rgba(239, 68, 68, 0.1);
}

.status-pass {
  color: #10b981;
  font-weight: bold;
}

.status-fail {
  color: #ef4444;
  font-weight: bold;
}

.ai-tips {
  margin-top: 20px;
  border-radius: 8px;
  overflow: hidden;
  background-color: #18181b;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.ai-tips-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background-color: #27272a;
  cursor: pointer;
}

.ai-tips-header h3 {
  margin: 0;
  color: #10b981;
  display: flex;
  align-items: center;
}

.ai-tips-header h3::before {
  content: "";
  margin-right: 10px;
}

.dropdown-arrow {
  transition: transform 0.3s;
}

.dropdown-arrow.rotated {
  transform: rotate(180deg);
}

.tips-content {
  padding: 15px 20px;
  background-color: #18181b;
}

.tip {
  padding: 15px;
  margin-bottom: 12px;
  background-color: #27272a;
  border-left: 3px solid #10b981;
  border-radius: 0 4px 4px 0;
  color: #e2e8f0;
  text-align: left;
  line-height: 1.5;
}

.tip h3, .tip h4 {
  color: #10b981;
  margin-top: 0;
  margin-bottom: 10px;
  font-weight: 600;
  text-align: left;
}

.tip p {
  margin: 8px 0;
  text-align: left;
}

.loading-spinner {
  padding: 15px;
  text-align: left;
  color: #d1d5db;
}

.tips-btn {
  display: block;
  margin: 15px 0 0;
  background-color: #10b981;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

  .tips-btn:hover {
    background-color: #059669;
  }

  .tips-btn:disabled {
    background-color: #374151;
    cursor: not-allowed;
  }

  .button-container .btn {
    min-width: 100px;
    position: relative;
  }

  .button-container .btn:disabled {
    background-color: #4b5563;
    cursor: not-allowed;
  }

  .button-container .btn:disabled::after {
    content: "";
    position: absolute;
    top: 50%;
    left: 50%;
    width: 20px;
    height: 20px;
    margin: -10px 0 0 -10px;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-top-color: #ffffff;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }
</style>
