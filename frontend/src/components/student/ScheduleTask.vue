<template>
  <div class="schedule-task-container">
    <!-- Header -->
    <div class="std-dashboard-header">
      <div class="std-dashboard-logo">
        <img src="@/assets/header-logo.png" alt="Acedemy" />
      </div>
      <div class="std-dashboard-user-info">
        <span class="std-dashboard-user-id">{{ username || '2XFXXXXXX' }}</span>
        <button class="std-dashboard-sign-out-btn" @click="signOut">SIGN OUT</button>
      </div>
    </div>
    
    <!-- Courses Banner -->
    <div class="std-dashboard-courses-banner">
      <h1>SCHEDULE TASK</h1>
      <div class="std-dashboard-ai-toggle">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <rect width="7" height="7" x="3" y="3" rx="1"></rect>
          <rect width="7" height="7" x="3" y="14" rx="1"></rect>
          <path d="M14 4h7"></path>
          <path d="M14 9h7"></path>
          <path d="M14 15h7"></path>
          <path d="M14 20h7"></path>
        </svg>
      </div>
    </div>
    
    <!-- Schedule task content -->
    <div class="schedule-task-content">
      <div class="schedule-form-container">
        <h2>Create Your Study Plan</h2>
        
        <form class="schedule-form">
          <div class="form-group">
            <label for="taskName">Task/Subject</label>
            <input 
              type="text" 
              id="taskName" 
              v-model="formData.taskName" 
              placeholder="Enter subject or topic name"
              required
            />
          </div>
          
          <div class="form-group">
            <label for="difficulty">Difficulty Level</label>
            <select id="difficulty" v-model="formData.difficulty" required>
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>
          
          <div class="form-group">
            <label for="priority">Priority</label>
            <select id="priority" v-model="formData.priority" required>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>
          
          <div class="form-group">
            <label for="dueDate">Due Date</label>
            <input 
              type="date" 
              id="dueDate" 
              v-model="formData.dueDate"
              required
            />
          </div>
          
          <div class="form-group">
            <label for="hoursPerDay">Study hours per day</label>
            <input
              type="number"
              id="hoursPerDay"
              v-model.number="formData.hoursPerDay"
              min="0.5"
              max="12"
              step="0.5"
              required
            />
          </div>

          <div class="form-actions">
            <button type="button" class="download-btn" @click="generateStudyPlan" :disabled="loading">
              {{ loading ? 'Generating plan...' : 'Generate Study Plan' }}
            </button>
            <router-link to="/student/CourseDashboard" class="back-link">Back to dashboard</router-link>
          </div>
          <p v-if="error" class="plan-error">{{ error }}</p>
        </form>
      </div>
      
      <!-- Study Plan Result -->
      <div v-if="showStudyPlan" class="study-plan-result">
        <h2>Your Personalized Study Plan</h2>
        <div class="study-plan-summary">
          <div class="summary-item">
            <span class="summary-label">Subject:</span>
            <span class="summary-value">{{ formData.taskName }}</span>
          </div>
          <div class="summary-item">
            <span class="summary-label">Difficulty:</span>
            <span class="summary-value">{{ formData.difficulty }}</span>
          </div>
          <div class="summary-item">
            <span class="summary-label">Due Date:</span>
            <span class="summary-value">{{ formatDate(formData.dueDate) }}</span>
          </div>
        </div>
        
        <div class="study-schedule">
          <h3>Weekly Schedule</h3>
          <div class="schedule-grid">
            <div v-for="day in studyPlan.schedule" :key="day.day" class="schedule-day">
              <h4>{{ day.day }}</h4>
              <div v-for="(session, idx) in day.sessions" :key="idx" class="schedule-session">
                <div class="session-time">{{ session.time }}</div>
                <div class="session-activity">{{ session.activity }}</div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="study-recommendations">
          <h3>Recommendations</h3>
          <ul>
            <li v-for="(rec, idx) in studyPlan.recommendations" :key="idx">
              {{ rec }}
            </li>
          </ul>
        </div>
        
        <div class="plan-actions">
          <button @click="printStudyPlan" class="print-btn">Print Study Plan</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'ScheduleTask',
  data() {
    return {
      userId: localStorage.getItem('user_id'),
      username: localStorage.getItem('username'),
      formData: {
        taskName: '',
        dueDate: '',
        difficulty: 'intermediate',
        priority: 'medium',
        hoursPerDay: 2
      },
      loading: false,
      error: null,
      showStudyPlan: false,
      studyPlan: {
        schedule: [],
        recommendations: []
      }
    };
  },
  methods: {
    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    },
    formatDate(dateString) {
      if (!dateString) return '';
      const options = { year: 'numeric', month: 'long', day: 'numeric' };
      return new Date(dateString).toLocaleDateString(undefined, options);
    },
    printStudyPlan() {
      window.print();
    },
    async generateStudyPlan() {
      if (!this.formData.taskName || !this.formData.dueDate) {
        this.error = 'Please enter a subject and a due date.';
        return;
      }
      this.loading = true;
      this.error = null;
      try {
        const response = await axios.post(`${this.$baseUrl}/api/study-planner`, {
          subject: this.formData.taskName,
          difficulty: this.formData.difficulty,
          priority: this.formData.priority,
          due_date: this.formData.dueDate,
          hours_per_day: this.formData.hoursPerDay
        }, { timeout: 120000 });
        this.studyPlan = response.data;
        this.showStudyPlan = true;
      } catch (err) {
        console.error('Study plan error:', err);
        this.error = (err.response && err.response.data && err.response.data.detail)
          || 'Could not generate a study plan. Please try again.';
        this.showStudyPlan = false;
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: 'Arial', sans-serif;
}

.schedule-task-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #f9f9f9;
}

/* Header Styles */
.std-dashboard-header {
  height: 60px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 15px;
  border-bottom: 1px solid #e0e0e0;
  background-color: white;
}

.std-dashboard-logo img {
  height: 40px;
  width: auto;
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

/* Courses Banner Styles */
.std-dashboard-courses-banner {
  height: 60px;
  background-color: #b22222;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 15px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  font-weight: bold;
  font-size: 20px;
  text-transform: uppercase;
}

.std-dashboard-courses-banner h1 {
  font-size: 18px;
  letter-spacing: 0.5px;
}

.std-dashboard-ai-toggle {
  background-color: white;
  width: 30px;
  height: 30px;
  border-radius: 5px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #333;
  transition: transform 0.2s ease;
}

.std-dashboard-ai-toggle:hover {
  transform: scale(1.05);
}

/* Schedule Task Content Styles */
.schedule-task-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}

/* Form Styles */
.schedule-form-container {
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  padding: 25px;
  max-width: 700px;
  margin: 20px auto;
}

.schedule-form-container h2 {
  margin-bottom: 20px;
  color: #333;
  font-size: 24px;
  text-align: center;
}

.schedule-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 15px;
}

.form-group label {
  font-weight: bold;
  color: #555;
  font-size: 14px;
  min-width: 120px;
  text-align: right;
}

.form-group input,
.form-group textarea,
.form-group select {
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  transition: border-color 0.3s;
  flex: 1;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
  border-color: #b22222;
  outline: none;
}

.form-actions {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.save-plan-btn,
.download-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s, transform 0.2s;
  flex: 1;
}

.save-plan-btn {
  background-color: #b22222;
  color: white;
  margin-right: 10px;
}

.download-btn {
  background-color: #333;
  color: white;
}

.save-plan-btn:hover,
.download-btn:hover {
  transform: translateY(-2px);
}

.save-plan-btn:hover {
  background-color: #930000;
}

.download-btn:hover {
  background-color: #000;
}

/* Study Plan Form Specific Styles */
.form-group input[type="number"] {
  width: 100px;
}

/* Study Plan Result Styles */
.study-plan-result {
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  padding: 25px;
  max-width: 800px;
  margin: 30px auto;
}

.study-plan-result h2 {
  color: #333;
  font-size: 24px;
  text-align: center;
  margin-bottom: 20px;
}

.study-plan-summary {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  background-color: #f9f9f9;
  padding: 15px;
  border-radius: 6px;
  margin-bottom: 25px;
}

.summary-item {
  margin: 5px 10px;
}

.summary-label {
  font-weight: bold;
  color: #555;
  margin-right: 5px;
}

.summary-value {
  color: #222;
}

.study-schedule, .study-recommendations {
  margin-bottom: 25px;
}

.study-schedule h3, .study-recommendations h3 {
  font-size: 18px;
  color: #333;
  margin-bottom: 15px;
  border-bottom: 1px solid #eee;
  padding-bottom: 10px;
}

.schedule-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 15px;
}

.schedule-day {
  background-color: #f9f9f9;
  border-radius: 6px;
  padding: 12px;
}

.schedule-day h4 {
  font-size: 16px;
  margin-bottom: 10px;
  color: #444;
  text-align: center;
}

.schedule-session {
  background-color: white;
  border-left: 3px solid #b22222;
  padding: 10px;
  margin-bottom: 8px;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.session-time {
  font-size: 14px;
  font-weight: bold;
  color: #555;
  margin-bottom: 5px;
}

.session-activity {
  font-size: 14px;
  color: #333;
}

.study-recommendations ul {
  list-style-type: disc;
  padding-left: 25px;
}

.study-recommendations li {
  margin-bottom: 10px;
  line-height: 1.4;
}

.plan-actions {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.print-btn, .save-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s, transform 0.2s;
}

.print-btn {
  background-color: #333;
  color: white;
}

.save-btn {
  background-color: #007bff;
  color: white;
}

.print-btn:hover, .save-btn:hover {
  transform: translateY(-2px);
}

.print-btn:hover {
  background-color: #000;
}

.save-btn:hover {
  background-color: #0056b3;
}

.form-actions {
  display: flex;
  gap: 15px;
  margin-top: 20px;
}

@media print {
  .std-dashboard-header, 
  .std-dashboard-courses-banner, 
  .schedule-form-container,
  .plan-actions {
    display: none;
  }
  
  .study-plan-result {
    box-shadow: none;
    margin: 0;
    padding: 0;
  }
}

.back-link {
  margin-left: 12px;
  color: #555;
  font-size: 14px;
}

.plan-error {
  margin-top: 10px;
  color: #c0392b;
}
</style>
