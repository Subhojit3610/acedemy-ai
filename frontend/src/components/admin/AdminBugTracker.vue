<template>
  <div class="app-container">
    <div class="header">
      <div class="logo">
        <img src="@/assets/header-logo.png" alt="Acedemy" />
      </div>
      <div class="user-info">
        <span class="user-id">{{ username || 'ADMIN' }}</span>
        <button class="sign-out-btn" @click="signOut">SIGN OUT</button>
      </div>
    </div>

    <div class="bug-banner">
      <h1>BUG TRACKER</h1>
    </div>

    <div class="main-content">
      <!-- Show loading message while fetching data -->
      <div v-if="loading" class="loading-state">Loading...</div>

      <!-- Show tracker table once data is loaded -->
      <div v-else class="tracker-table">
        <div class="table-header">
          <span>Bug ID</span>
          <span>Title</span>
          <span>Priority</span>
          <span>Status</span>
          <span>Category</span>
          <span>Actions</span>
        </div>
        <div v-for="bug in paginatedBugs" :key="bug.id" class="bug-card">
          <div class="bug-header">
            <span class="bug-id">{{ bug.id }}</span>
            <span class="bug-title">{{ bug.subject }}</span>
            <span class="priority" :class="bug.priority.toLowerCase()">{{ bug.priority.toUpperCase() }}</span>
            <span class="status">{{ bug.status }}</span>
            <span class="category">{{ bug.category }}</span>
            <button class="expand-btn" @click="bug.expanded = !bug.expanded">
              {{ bug.expanded ? 'Collapse' : 'Expand' }}
            </button>
          </div>

          <div v-if="bug.expanded" class="bug-details">
            <div class="details-grid">
              <div class="detail-item">
                <label>Description:</label>
                <p>{{ bug.description }}</p>
              </div>
              <div class="actions">
                <button class="action-btn fix" @click="fetchBugFixSuggestion(bug)" :disabled="bug.isLoading">
                  <span v-if="!bug.isLoading">FIX IT</span>
                  <span v-else class="loading-text">
                    <span class="spinner-small"></span>
                    LOADING...
                  </span>
                </button>
                <button class="action-btn close" @click="closeIssue(bug.id)">CLOSE ISSUE</button>
              </div>

              <!-- Display the fix suggestions if available -->
              <div v-if="bug.isLoading" class="loading-suggestion">
                <div class="spinner"></div>
                <p>Generating bug fix suggestions...</p>
              </div>
              <div v-else-if="bug.fixSuggestion" class="fix-suggestions">
                <h3>Bug Fix Suggestions</h3>
                <div class="suggestion-content">
                  <pre>{{ bug.fixSuggestion }}</pre>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="pagination">
        <button :disabled="currentPage === 1" @click="currentPage--" class="page-btn">Previous</button>
        <span class="page-info">Page {{ currentPage }} of {{ totalPages }}</span>
        <button :disabled="currentPage === totalPages" @click="currentPage++" class="page-btn">Next</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      username: "",
      search: "",
      selectedPriority: "",
      selectedStatus: "",
      selectedSource: "",
      dateFrom: "",
      dateTo: "",
      bugs: [],
      currentPage: 1,
      itemsPerPage: 5,
      loading: true,
      user_id:localStorage.getItem('user_id'),
    };
  },
  created() {
    // Fetch bug data from API
    axios.get(`${this.$baseUrl}/api/support-tickets`)
      .then(response => {
        this.bugs = response.data.map(bug => ({
          id: bug.id,
          subject: bug.subject,
          description: bug.description || "No description available",
          priority: bug.priority.toUpperCase(),
          status: bug.status,
          category: bug.category || "Uncategorized",
          expanded: false,
          showSuggestion: false,
          isLoading: false,
          fixSuggestion: null
        }));
      })
      .catch(error => {
        console.error("Error fetching bugs:", error);
      })
      .finally(() => {
        this.loading = false; // Set loading to false after fetching
      });

    // Check localStorage for saved state
    const savedState = localStorage.getItem('sidebarCollapsed');
    this.isSidebarCollapsed = savedState !== null ? JSON.parse(savedState) : true;

    // Get username from localStorage
    this.username = localStorage.getItem('username') || 'ADMIN';
  },
  computed: {
    filteredBugs() {
      return this.bugs.filter(bug => {
        const matchesPriority = !this.selectedPriority || bug.priority === this.selectedPriority;
        const matchesStatus = !this.selectedStatus || bug.status === this.selectedStatus;
        const matchesSource = !this.selectedSource || bug.category === this.selectedSource;
        const matchesSearch = !this.search || 
          bug.id.toString().includes(this.search) || 
          (bug.description && bug.description.toLowerCase().includes(this.search.toLowerCase())) ||
          (bug.subject && bug.subject.toLowerCase().includes(this.search.toLowerCase()));
        
        return matchesPriority && matchesStatus && matchesSource && matchesSearch;
      });
    },
    paginatedBugs() {
      const start = (this.currentPage - 1) * this.itemsPerPage;
      return this.filteredBugs.slice(start, start + this.itemsPerPage);
    },
    totalPages() {
      return Math.ceil(this.filteredBugs.length / this.itemsPerPage);
    }
  },
  watch: {
    filteredBugs() {
      this.currentPage = 1;
    }
  },
  methods: {
    signOut() {
      localStorage.clear();
      this.$router.push('/');
    },
    async closeIssue(ticketId) {
    try {
      // Send DELETE request to the server
      await axios.delete(`${this.$baseUrl}/api/support-tickets/${ticketId}`);
      // Refresh the page after successful deletion
      window.location.reload();
    } catch (error) {
      console.error(`Error closing issue with ID ${ticketId}:`, error);
      alert('Failed to close the issue. Please try again.');
    }
  },
    
    // Sanitize text by removing special characters and alphanumeric values
    sanitizeText(text) {
      if (!text) return '';
      
      // Replace special characters and alphanumeric values with empty string
      return text.replace(/[^a-zA-Z\s.,;:()]/g, '');
    },
    
    async fetchBugFixSuggestion(bug) {
      try {
        // Set loading state
        this.$set(bug, 'isLoading', true);
        
        const response = await fetch(`${this.$baseUrl}/api/bug-fix-assistant`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({ bug_description: bug.description })
        });

        if (!response.ok) throw new Error("Failed to fetch fix suggestions");

        const data = await response.json();
        // Sanitize the text before setting it
        const sanitizedSuggestion = this.sanitizeText(data.bug_fix_suggestions);
        this.$set(bug, 'fixSuggestion', sanitizedSuggestion);
      } catch (error) {
        console.error("Error fetching fix suggestions:", error);
        // Optionally set an error message
        this.$set(bug, 'fixSuggestion', 'Failed to generate fix suggestions. Please try again.');
      } finally {
        // Clear loading state
        this.$set(bug, 'isLoading', false);
      }
    }
  }
};
</script>

<style>
.loading-state {
  text-align: center;
  font-size: 18px;
  font-weight: bold;
  color: #555;
  margin-top: 20px;
}
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: 'Arial', sans-serif;
}

.app-container {
  height: 100vh;
  overflow: hidden;
  background-color: #f9f9f9;
  display: flex;
  flex-direction: column;
}

.header {
  height: 60px;
  background-color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 15px;
  border-bottom: 1px solid #e0e0e0;
}

.logo img {
  height: 40px;
  width: auto;
}

.bug-banner {
  height: 60px;
  background-color: #b22222;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 15px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.bug-banner h1 {
  font-size: 18px;
  letter-spacing: 0.5px;
  font-weight: bold;
  text-transform: uppercase;
}

.ai-toggle {
  cursor: pointer;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-id {
  color: #333;
}

.sign-out-btn {
  padding: 6px 12px;
  background-color: #b22222;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
  letter-spacing: 0.5px;
  font-size: 12px;
  text-transform: uppercase;
  transition: opacity 0.2s;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding-bottom: 20px;
}

.cards {
  padding-top: 20px;
  display: flex;
  gap: 20px;
  justify-content: center;
  align-items: center;
}

.stat-card {
  background-color: #ffd700;
  color: #333;
  padding: 20px;
  border-radius: 8px;
  width: 350px;
  text-align: left;
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
}

.stat-value {
  font-size: 42px;
  font-weight: bold;
  color: #333;
}

.stat-title {
  font-size: 18px;
  font-weight: bold;
  margin-top: 5px;
  color: #333;
}

.stat-footer {
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  padding-top: 10px;
  margin-top: 15px;
  font-size: 14px;
  color: #666;
  cursor: pointer;
}

.content-section {
  padding: 20px;
  background-color: #f9f9f9;
}

.bug-card {
  background: white;
  border-radius: 8px;
  margin-bottom: 15px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

.bug-header {
  padding: 15px;
  background-color: #f5f5f5;
  display: grid;
  grid-template-columns: 0.7fr 1fr 0.7fr 0.7fr 0.7fr 0.7fr 0.5fr;
  align-items: center;
  gap: 10px;
}

.action-btn {
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  color: white;
  cursor: pointer;
  font-weight: bold;
  transition: opacity 0.2s;
  font-size: 12px;
}

.action-btn:hover {
  opacity: 0.9;
}

.action-btn.apply { background-color: #4CAF50; }
.action-btn.fix { background-color: #2196F3; }
.action-btn.close { background-color: #f44336; }

.action-btn:disabled {
  background-color: #9e9e9e;
  cursor: not-allowed;
  opacity: 0.7;
}

.bug-details {
  padding: 20px;
  background-color: white;
  max-width: 800px;  
}

.details-grid {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-bottom: 20px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: flex-start;  
}

.detail-item label {
  font-weight: bold;
  color: #333;
  font-size: 14px;
  text-align: left;
}

.detail-item p {
  background-color: #f8f9fa;
  padding: 12px;
  border-radius: 4px;
  margin: 0;
  line-height: 1.5;
  color: #555;
  width: 100%;  
  text-align: left;
}

.actions {
  margin: 20px 0;
  display: flex;
  justify-content: flex-start;
  gap: 10px; /* Add gap between buttons */
}

.suggestion-details {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.action-buttons {
  margin-top: 20px;
  display: flex;
  gap: 12px;
}

.filter-panel {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
  padding: 15px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.search-bar, .filter-dropdown {
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  margin-right: 10px;
}

.search-bar {
  width: 300px;
}

.date-filter {
  display: flex;
  gap: 10px;
}

.date-input {
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  width: 150px;
}

.filter-dropdown {
  min-width: 150px;
}

.priority {
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: bold;
}

.high { background-color: #ffebee; color: #d32f2f; }
.medium { background-color: #fff3e0; color: #f57c00; }
.low { background-color: #e8f5e9; color: #388e3c; }

.table-header {
  display: grid;
  grid-template-columns: 0.7fr 1fr 0.7fr 0.7fr 0.7fr 0.7fr 0.5fr;
  gap: 10px;
  padding: 15px;
  align-items: center;
}

.table-header span {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  text-align: center;
  min-height: 40px; 
}

.table-header span:first-child {
  justify-content: flex-start;
}

.table-header span:nth-child(2) {
  justify-content: flex-start;
}

.table-header span:nth-child(3) {
  justify-content: center;
  display: flex;
  align-items: center;
  margin: 0;
  min-width: 80px;
  padding: 4px 8px;
}

.table-header span:nth-child(4) {
  justify-content: center;
  display: flex;
  align-items: center;
  min-width: 100px;
  padding: 4px 8px;
}

.bug-header > * {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  text-align: center;
  min-height: 40px; 
}

.bug-id {
  justify-content: flex-start;
}

.bug-title {
  justify-content: flex-start;
}

.expand-btn {
  width: 100%;
  justify-content: center;
}

.priority {
  margin: 0 auto;
  min-width: 80px;
}

.status {
  min-width: 100px;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
  padding: 20px 0;
}

.page-btn {
  padding: 6px 12px;
  border: 1px solid #ddd;
  background-color: white;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 12px;
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-btn:not(:disabled):hover {
  background-color: #f0f0f0;
}

.page-info {
  font-size: 14px;
  color: #666;
}

.profile-icon {
  color: #333;
  width: 24px;
  height: 24px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #2196F3;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 20px auto;
}

.spinner-small {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid #ffffff;
  border-top: 2px solid transparent;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-right: 8px;
  vertical-align: middle;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-suggestion {
  margin-top: 20px;
  padding: 25px 15px;
  border-radius: 8px;
  background-color: #f0f7ff;
  border: 1px solid #c2e0ff;
  width: 100%;
  text-align: center;
}

.loading-suggestion p {
  color: #0066cc;
  font-size: 16px;
  margin-top: 10px;
  font-weight: 500;
}

.loading-text {
  display: flex;
  align-items: center;
  justify-content: center;
}

.fix-suggestions {
  margin-top: 20px;
  padding: 15px;
  border-radius: 8px;
  background-color: #f0f7ff;
  border: 1px solid #c2e0ff;
  width: 100%;
}

.fix-suggestions h3 {
  color: #0066cc;
  font-size: 18px;
  margin-bottom: 12px;
  border-bottom: 1px solid #c2e0ff;
  padding-bottom: 8px;
  text-align: left;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.suggestion-content {
  max-height: 300px;
  overflow-y: auto;
  padding: 10px 5px;
  width: 100%;
}

.fix-suggestions pre {
  font-family: 'Courier New', monospace;
  white-space: pre-wrap;
  line-height: 1.5;
  color: #111;
  padding: 10px 15px;
  background-color: #fff;
  border-radius: 4px;
  border-left: 3px solid #0066cc;
  overflow-x: auto;
  font-size: 14px;
  text-align: left;
  margin: 0;
  width: 100%;
  font-weight: 500;
}
</style>