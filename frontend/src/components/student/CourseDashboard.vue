<template>
  <div class="std-dashboard-app-container">
    <!-- Sidebar -->
    <div :class="['std-dashboard-sidebar', { 'std-dashboard-collapsed': isSidebarCollapsed }]">
      <div class="std-dashboard-sidebar-toggle" @click="toggleSidebar">
        <span>{{ isSidebarCollapsed ? '→' : 'CLOSE' }}</span>
      </div>
      <div class="std-dashboard-sidebar-content">
        <div class="std-dashboard-sidebar-items">
          
          
          <router-link to="/student/CourseDashboard" class="std-dashboard-sidebar-item active">
            <img src="@/assets/house.svg" alt="Dashboard" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">DASHBOARD</span>
          </router-link>
          
          <router-link to="/student/ChatBot" class="std-dashboard-sidebar-item">
            <img src="@/assets/ai-assistant.svg" alt="AI Assistant" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">AI ASSISTANT</span>
          </router-link>

          <router-link to="/student/ScheduleTask" class="std-dashboard-sidebar-item">
            <img src="@/assets/ai-assistant.svg" alt="Study Planner" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">STUDY PLANNER</span>
          </router-link>
          
          <router-link to="/student/SupportTicket" class="std-dashboard-sidebar-item">
            <img src="@/assets/ticket.svg" alt="Support" width="20" height="20" />
            <span v-if="!isSidebarCollapsed">SUPPORT</span>
          </router-link>
        </div>
        <div class="std-dashboard-separator"></div>
        <div class="std-dashboard-profile-section">
          <div class="std-dashboard-profile-icon"><span>A</span></div>
          <span v-if="!isSidebarCollapsed">MY PROFILE</span>
        </div>
      </div>
    </div>
    <!-- Main Content -->
    <!-- filepath: c:\Users\Dell\Downloads\soft-engg-project-jan-2025-se-Jan-36\frontend\src\components\student\CourseDashboard.vue -->
    <div class="std-dashboard-main-content">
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
        <h1>MY COURSES</h1>
        
      </div>
      <!-- CGPA Section -->
      
      <!-- Courses Grid -->
      <div v-if="loading" class="std-dashboard-loading">Loading...</div>
      <div v-else-if="courses.length === 0" >No courses available</div>
      <div v-else class="std-dashboard-courses-grid">
        <div
          v-for="course in courses"
          :key="course.id"
          class="std-dashboard-course-card"
          @click="navigateToContent(course.id, course.course_name)"
        >
          <h2>{{ course.course_name }}</h2>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      isSidebarCollapsed: true,
      userId: localStorage.getItem('user_id'),
      username: '',
      courses: [],
      loading: true, // New state to track loading
      sidebarItems: [
        { label: 'SEARCH', icon: 'search.svg', active: false },
        { label: 'DASHBOARD', icon: 'house.svg', active: true },
        { label: 'AI ASSISTANT', icon: 'ai-assistant.svg', active: false },
        { label: 'SUPPORT', icon: 'ticket.svg', active: false }
      ]
    };
  },

  created() {
    // Check localStorage for saved state
    const savedState = localStorage.getItem('sidebarCollapsed');
    if (savedState !== null) {
      this.isSidebarCollapsed = JSON.parse(savedState);
    } else {
      // If no saved state, set to collapsed by default
      this.isSidebarCollapsed = true;
    }

    // Get username from localStorage
    this.username = localStorage.getItem('username') || '2XFXXXXXX';
  },

  methods: {
    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed;
      // Save the current state to localStorage
      localStorage.setItem('sidebarCollapsed', JSON.stringify(this.isSidebarCollapsed));
    },
    async fetchCourses() {
      try {
        const response = await axios.get(`${this.$baseUrl}/api/courses/${this.userId}`);
        this.courses = response.data;
      } catch (error) {
        console.error('Error fetching course:', error);
      } finally {
        this.loading = false; // Set loading to false after fetch is complete
      }
    },
    navigateToContent(courseId, courseName) {
      console.log('Navigating to course content:', courseId, courseName);

      // Store course information in localStorage for persistence
      localStorage.setItem('currentCourseId', courseId);
      localStorage.setItem('courseName', courseName);

      this.$router.push({
        name: 'CourseContent',
        params: { courseId: courseId }
      });
    },
    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    }
  },
  mounted() {
    this.fetchCourses();
  }
};
</script>

<style>
.std-dashboard-loading {
  text-align: center;
  font-size: 24px; /* Increased font size */
  font-weight: bold;
  color: #555;
  margin-top: 40px; /* Increased margin for better spacing */
  letter-spacing: 1px; /* Added letter spacing for better readability */
  padding-top:25px
}
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: 'Arial', sans-serif;
}

.std-dashboard-app-container {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background-color: #f9f9f9;
}

/* Sidebar Styles */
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

/* Main Content Styles */
.std-dashboard-main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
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

/* CGPA Section Styles */
.std-dashboard-cgpa-section {
  padding: 10px;
  font-size: 14px;
  text-align: left;
  background-color: white;
  margin: 15px;
  border-radius: 5px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  display: flex;
  align-items: center;
  gap: 10px;
  width: fit-content;
  font-weight: bold; 
}

.std-dashboard-cgpa-value {
  font-size: 14px;
  color: black;
  font-weight: bold; 
}

/* Courses Grid Styles */
.std-dashboard-courses-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  padding: 0 15px 15px;
  margin-top: 30px;
}

/* Course Card Styles */
.std-dashboard-course-card {
  width: 350px;
  height: 180px;
  background-color: #b22222;
  color: white;
  padding: 20px;
  border-radius: 8px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  cursor: pointer;
}

.std-dashboard-course-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
}

.std-dashboard-course-card h2 {
  font-size: 22px;
  margin-bottom: 10px;
  letter-spacing: 0.5px;
}

.std-dashboard-course-card p {
  font-size: 14px;
  line-height: 1.4;
  opacity: 0.9;
}
</style>




