<template>
  <div class="std-dashboard-app-container">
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
          
          <router-link to="/student/SupportTicket" class="std-dashboard-sidebar-item active">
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

    <!-- Main Content -->
    <div class="std-dashboard-main-content">
      <!-- Header -->
      <div class="support-ticket-header">
        <div class="std-dashboard-logo">
          <img src="@/assets/header-logo.png" alt="Acedemy" />
        </div>
        <div class="std-dashboard-user-info">
            <span class="std-dashboard-user-id">{{ username || '2XFXXXXXX' }}</span>
            <button class="std-dashboard-sign-out-btn" @click="signOut">SIGN OUT</button>
        </div>
      </div>
      
      <!-- Support Banner -->
      <div class="support-ticket-banner">
        <h1>SUPPORT TICKET</h1>
      </div>
      
      <!-- Support Ticket Form -->
      <div class="support-ticket-wrapper">
        <div class="support-ticket-box">
          <h2>CREATE NEW SUPPORT TICKET</h2>
          <form @submit.prevent="submitTicket">
            <div class="support-ticket-form-group">
              <label for="subject">Subject:</label>
              <input type="text" id="subject" v-model="ticket.subject" required />
            </div>

            <div class="support-ticket-form-group">
              <label for="description">Description:</label>
              <textarea id="description" v-model="ticket.description" placeholder="Type your message..." required></textarea>
            </div>

            <div class="support-ticket-form-group">
              <label for="category">Category:</label>
              <select id="category" v-model="ticket.category" required>
                <option value="" disabled>Select one...</option>
                <option value="technical">Technical Issue</option>
                <option value="billing">Academic Issue</option>
                <option value="general">General Question</option>
              </select>
            </div>

            <div class="support-ticket-form-group">
              <label for="priority">Priority:</label>
              <select id="priority" v-model="ticket.priority" required>
                <option value="" disabled>Select one...</option>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>
            <button type="submit" class="support-ticket-submit-btn">Submit</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'SupportTicket',
  data() {
    return {
      isSidebarCollapsed: true,
      username: '', // Add username property
      ticket: {
        subject: '',
        description: '',
        category: '',
        priority: '',
        attachment: null
      }
    };
  },
  methods: {
    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed;
    },
    handleFileUpload(event) {
      this.ticket.attachment = event.target.files[0];
    },
    async submitTicket() {
      const payload = {
        subject: this.ticket.subject,
        description: this.ticket.description,
        category: this.ticket.category,
        priority: this.ticket.priority,
        status: 'PENDING'
      };

      try {
        const response = await fetch(`${this.$baseUrl}/api/create-support-ticket`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(payload)
        });

        if (!response.ok) {
          throw new Error('Failed to submit ticket');
        }

        alert('Support ticket submitted successfully!');
        this.ticket = { subject: '', description: '', category: '', priority: '', attachment: null };
      } catch (error) {
        console.error('Error submitting ticket:', error);
        alert('There was an error submitting your ticket. Please try again.');
      }
    },
    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    }
  },
  mounted() {
    this.isSidebarCollapsed = true;

    // Get username from localStorage
    this.username = localStorage.getItem('username') || '2XFXXXXXX';
  }
};
</script>

<style>
.ticket-container {
  width: 100%;
}

.support-ticket-header {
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

/* Add these new styles */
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

.std-dashboard-main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

/* Add Banner Styles if not already present */
.support-ticket-banner {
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

.support-ticket-banner h1 {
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

/* Support Ticket Form Styles */
.support-ticket-wrapper {
  display: flex;
  justify-content: center;
  padding: 30px;
}

.support-ticket-box {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  width: 600px;
}

.support-ticket-box h2 {
  text-align: center;
  margin-bottom: 25px;
  color: #333;
  font-size: 18px;
  font-weight: bold;
}

.support-ticket-form-group {
  margin-bottom: 20px;
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 15px;
  align-items: start;
}

.support-ticket-form-group label {
  padding-top: 10px;
  font-weight: bold;
  color: #333;
  font-size: 14px;
}

.support-ticket-form-group input,
.support-ticket-form-group textarea,
.support-ticket-form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  font-size: 14px;
  transition: border-color 0.2s ease;
}

.support-ticket-form-group textarea {
  height: 120px;
  resize: vertical;
}

.support-ticket-form-group input:focus,
.support-ticket-form-group textarea:focus,
.support-ticket-form-group select:focus {
  outline: none;
  border-color: #b22222;
}

.support-ticket-form-group input[type="file"] {
  border: none;
  padding: 0;
}

.support-ticket-submit-btn {
  width: 100%;
  padding: 12px;
  background: #b22222;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  transition: background-color 0.2s ease;
}

.support-ticket-submit-btn:hover {
  background: #000;
}
</style>
