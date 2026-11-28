<template>
  <div class="chatbot-container">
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
          
          <router-link to="/student/ChatBot" class="std-dashboard-sidebar-item active">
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
          <div class="std-dashboard-profile-icon">
            <span>A</span>
          </div>
          <span v-if="!isSidebarCollapsed">MY PROFILE</span>
        </div>
      </div>
    </div>
    <div :class="['std-dashboard-main-content', { 'collapsed': isSidebarCollapsed }]">
      <div>
        <!-- Header -->
        <div class="std-dashboard-header">
          <div class="std-dashboard-left">
            <div class="std-dashboard-header-group">
              <div class="std-dashboard-logo">
                <img src="@/assets/header-logo.png" alt="Acedemy" />
              </div>
            </div>
          </div>
          <div class="std-dashboard-user-info">
            <span class="std-dashboard-user-id">{{username || '2XFXXXXXX'}}</span>
            <button class="std-dashboard-sign-out-btn" @click="signOut">SIGN OUT</button>
          </div>
        </div>
        <div class="navbar">
          <div class="nav-left">
            <div class="logo">AI Assistant</div>
          </div>
        </div>
        <!-- filepath: c:\Users\Dell\Downloads\soft-engg-project-jan-2025-se-Jan-36\frontend\src\components\student\ChatBot.vue -->
        <div class="main-content">
          <div class="left-column">
            <h3>Chat History</h3>
            <button @click="showNewTopicForm" class="new-topic-button">New Topic</button>
            <div v-if="isNewTopicFormVisible" class="new-topic-form">
              <input v-model="newTopicName" placeholder="Enter topic name" />
              <button @click="addNewTopic" class="add-topic-button">Add</button>
            </div>
            <ul>
              <li
                v-for="(chat, index) in chatHistory"
                :key="index"
                :class="['chat-item', { 'active-topic': selectedTopicId === chat.id }]"
              >
                <button @click="loadChat(chat.id)">{{ chat.topic }}</button>
              </li>
            </ul>
          </div>
          <div class="right-column">
            <div class="chat-window">
              <div v-if="!selectedTopicId" class="no-topic-selected">
                <p>Please add a topic or choose one from the history to start chatting.</p>
              </div>
              <div v-else>
                <!-- filepath: c:\Users\Dell\Downloads\soft-engg-project-jan-2025-se-Jan-36\frontend\src\components\student\ChatBot.vue -->
<div class="chat-messages" ref="chatMessages">
  <div
    v-for="(message, index) in messages"
    :key="index"
    :class="['chat-bubble', message.sender === 'assistant' ? 'assistant' : 'user']"
  >
    <span v-if="message.sender === 'assistant'" class="ai-icon">🤖</span>
    <span
      class="chat-text"
      v-if="message.sender === 'user'"
    >
      {{ message.message }}
    </span>
    <div
      class="chat-text markdown-content"
      v-else
      v-html="renderMarkdown(message.message)"
    ></div>
  </div>

  <!-- Loader or typing animation -->
  <div v-if="isTyping" class="chat-bubble assistant typing">
    <span class="ai-icon">🤖</span>
    <span class="dot-flashing"></span>
  </div>
</div>
              </div>
            </div>
            <div class="chat-input">
              <div class="recommendations">
                <button
                  class="recommendation"
                  :class="{ active: isResourceRecommendationActive }"
                  @click="toggleResourceRecommendation"
                >
                  Resource Recommendation
                </button>
              </div>
              <div class="input-container">
                <textarea v-model="newMessage" placeholder="Ask me anything..."></textarea>
                <button class="send-button" :disabled="isSending" @click="sendMessage">Ask</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
<script>
import { marked } from "marked";
export default {
  name: "ChatBot",
  data() {
    return {
      isResourceRecommendationActive: false, // Flag to toggle resource recommendation
      messages: [], // Stores chat messages
      newMessage: "", // Input for new messages
      isTyping: false, // Indicates if the assistant is typing
      placeholders: ["Search", "Reasoning", "Generate ideas", "Improve my writing"], // Recommendations
      apiUrl: this.$baseUrl + "/api/conversation", // Base API URL for conversations
      isSidebarCollapsed: true, // Sidebar state
      chatHistory: [], // List of topics
      isNewTopicFormVisible: false, // Visibility of the new topic form
      newTopicName: "", // Input for new topic name
      selectedTopicId: null, // Currently selected topic ID
      user_id : localStorage.getItem("user_id") , // Get user ID from localStorage
      username: localStorage.getItem("username") , // Get username from localStorage
        };
  },
  mounted() {
    this.fetchTopics();
    this.username = localStorage.getItem("username") || "2XFXXXXXX"; // Get username from localStorage
  },
  methods: {
    toggleResourceRecommendation() {
      this.isResourceRecommendationActive = !this.isResourceRecommendationActive;
    },
    async fetchTopics() {
      try {
        const response = await fetch(`${this.$baseUrl}/api/topics/${this.user_id}`);
        const data = await response.json();
        this.chatHistory = data;
      } catch (error) {
        console.error("Error fetching topics:", error);
      }
    },
    async loadChat(topicId) {
      this.selectedTopicId = topicId; // Set the selected topic
      try {
        const response = await fetch(`${this.apiUrl+'s'}/${this.user_id}/${topicId}`);
        if (!response.ok) {
          // Handle 404 error (no previous messages)
          if (response.status === 404) {
            console.warn("No messages found for the given user and conversation.");
            this.messages = []; // Set messages to an empty array
            return;
          }
          throw new Error(`Error: ${response.status} ${response.statusText}`);
        }
        const data = await response.json();
        this.messages = data; // Load previous messages
        this.scrollToBottom();
      } catch (error) {
        console.error("Error loading chat:", error);
        this.messages = []; // Open chat window even if there's an error
      }
    },
    async addNewTopic() {
      if (this.newTopicName.trim() === "") return;

      try {
        const response = await fetch(`${this.$baseUrl}/api/topics`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ user_id: this.user_id, topic_name: this.newTopicName }),
        });

        if (response.ok) {
          this.newTopicName = "";
          this.isNewTopicFormVisible = false;
          this.fetchTopics(); // Refresh topics after adding a new one
        } else {
          console.error("Error creating new topic:", response.statusText);
        }
      } catch (error) {
        console.error("Error creating new topic:", error);
      }
    },
      showNewTopicForm() {
        this.isNewTopicFormVisible = true;
      },
      async sendMessage() {
  if (this.newMessage.trim() === "") return;

  // Add user's message instantly to the chat window
  this.messages.push({ sender: "user", message: this.newMessage });

  const userMsg = this.newMessage;
  this.newMessage = ""; // Clear the input field
  this.scrollToBottom();
  this.isTyping = true; // Show typing animation

  try {
    const apiUrl = this.isResourceRecommendationActive
      ? `${this.$baseUrl}/api/resource-recommender`
      : `${this.apiUrl}`;

    const response = await fetch(apiUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: this.user_id,
        topic_id: this.selectedTopicId, // Include the topic_id in the request body
        query: userMsg,
      }),
    });

    const data = await response.json();
    this.isTyping = false; // Hide typing animation

    if (data.response) {
      // Push the assistant's response to the messages array
      this.messages.push({ sender: "assistant", message: data.response });
    } else if (data.result) {
      // Handle the specific case for resource recommendation
      this.messages.push({ sender: "assistant", message: data.result });
    } else {
      this.messages.push({
        sender: "assistant",
        message: "Sorry, I couldn't understand that.",
      });
    }

    // Turn off Resource Recommendation mode after one query
    if (this.isResourceRecommendationActive) {
      this.isResourceRecommendationActive = false;
    }
  } catch (error) {
    this.isTyping = false; // Hide typing animation
    this.messages.push({
      sender: "assistant",
      message: "Error reaching the server.",
    });
    console.error("API Error:", error);
  }
},

    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed;
    },
    scrollToBottom() {
      this.$nextTick(() => {
        const container = this.$refs.chatMessages;
        if (container) container.scrollTop = container.scrollHeight;
      });
    },
    handleRecommendation(option) {
      this.messages.push({ sender: "user", message: option });
      this.isTyping = true;
      setTimeout(() => {
        this.isTyping = false;
        this.sendMessage(option);
      }, 1000);
    },
    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    },
    renderMarkdown(content) {
      return marked(content); // Converts Markdown to HTML
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: 'Inter', sans-serif;
}

.chatbot-container {
  display: flex;
  height: 100vh;
  background: #121212;
  color: white;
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

.std-dashboard-main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  position: relative;
}

.std-dashboard-main-content.collapsed {
  width: calc(100% - 60px);
  margin-left: 0;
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

.navbar {
  height: 60px;
  background: #1e1e1e;
  border-bottom: 1px solid #333;
  display: flex;
  align-items: center;
  padding: 0 20px;
}

.logo {
  font-weight: bold;
  font-size: 20px;
  color: #bbb;
}

.main-content {
  display: flex;
  flex: 1;
  height: calc(100vh - 120px); /* Adjusted height to fit within the screen */
  overflow: hidden; /* Prevents overflow of content */
  position: relative; /* Allows absolute positioning of child elements */
}

.left-column {
  width: 250px;
  background: #222;
  color: white;
  padding: 20px;
  height: 100%;
  overflow-y: auto;
  text-align: left; /* Align text to the left */
}

.left-column h3 {
  margin-bottom: 10px;
}
.left-column ul {
  list-style: none; /* Removes the default bullet points */
  padding: 0; /* Removes default padding */
  margin: 0; /* Removes default margin */
}

.left-column li {
  margin-bottom: 8px; /* Adds spacing between list items */
}

.right-column {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
}
.new-topic-button {
  background: #333;
  color: #bbb;
  padding: 8px 12px;
  border-radius: 5px;
  cursor: pointer;
  font-size: 14px;
  border: none;
  margin-bottom: 10px;
  text-align: left; /* Align text to the left */
}

.new-topic-button:hover {
  background: #444;
}

.new-topic-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 10px;
}

.new-topic-form input {
  padding: 8px;
  border-radius: 5px;
  border: 1px solid #333;
  background: #1e1e1e;
  color: white;
}

.add-topic-button {
  background: #333;
  color: #bbb;
  padding: 8px 12px;
  border-radius: 5px;
  cursor: pointer;
  font-size: 14px;
  border: none;
}

.add-topic-button:hover {
  background: #444;
}

.chat-item button {
  width: 100%;
  background: none;
  border: none;
  color: white;
  text-align: left; /* Align text to the left */
  padding: 8px 0;
  cursor: pointer;
  font-size: 14px;
}
.chat-item.active-topic button {
  background-color: white; /* Highlight color for the selected topic */
  color: black;
  font-weight: bold;
}
.chat-item button:hover {
  background-color: white;
  color: black;
}

.chat-window {
  flex: 1; /* Takes remaining space */
  display: flex;
  flex-direction: column;
  padding: 20px;
  overflow-y: auto; /* Allows scrolling when content exceeds height */
  justify-content: space-between;
}
.chat-messages {
  flex: 1; /* Takes up all available space above chat-input */
  overflow-y: auto; /* Enables vertical scrolling for long messages */
  display: flex;
  flex-direction: column;
  padding-right: 10px; /* Adds padding for scrollbar spacing */
  padding-bottom: 10px; /* Adds padding to avoid overlap with chat-input */
  scrollbar-width: thin; /* For modern browsers, makes the scrollbar thinner */
  scrollbar-color: #333 #121212; /* Custom scrollbar colors */
}

.chat-messages::-webkit-scrollbar {
  width: 8px; /* Width of the scrollbar */
}

.chat-messages::-webkit-scrollbar-thumb {
  background-color: #333; /* Color of the scrollbar thumb */
  border-radius: 4px; /* Rounded edges for the scrollbar thumb */
}

.chat-messages::-webkit-scrollbar-track {
  background-color: #121212; /* Background color of the scrollbar track */
}

.chat-bubble {
  max-width: 60%; /* Reduced the maximum width of the bubble */
  padding: 25px;
  padding-left: 30px;
  padding-right: 15px;
  padding-top: 15px;
  padding-bottom: 15px;
  margin: 10px 0;
  border-radius: 12px;
  margin-bottom: 12px;
  word-wrap: break-word; /* Ensures long words break to the next line */
  overflow-wrap: break-word; /* Ensures content wraps properly */
  white-space: pre-wrap; /* Preserves line breaks and wraps text */
  box-sizing: border-box; /* Includes padding and border in width calculation */
  background: #333; /* Default background for assistant */
  color: #fff; /* Default text color for assistant */
}

.user {
  background: #bbb;
  color: #121212;
  align-self: flex-end; /* Aligns the user's messages to the right */
  text-align: right; /* Ensures text is right-aligned */
}

.assistant {
  background: #333; /* Background for assistant messages */
  color: #bbb;
  align-self: flex-start; /* Aligns the assistant's messages to the left */
  text-align: left; /* Ensures text is left-aligned */
}

.chat-input {
  display: flex;
  flex-direction: column;
  border-top: 1px solid #333;
  padding: 10px 20px;
  gap: 10px;
  background: #121212;
}

.recommendations {
  display: flex;
  gap: 10px;
}

.recommendation {
  background: #333;
  color: #bbb;
  padding: 8px 12px;
  border-radius: 5px;
  cursor: pointer;
  font-size: 14px;
  border: none;
}

.recommendation:hover {
  background: #444;
}

.input-container {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chat-input textarea {
  flex: 1;
  resize: none;
  height: 50px;
  padding: 12px;
  border: 1px solid #333;
  border-radius: 8px;
  font-size: 14px;
  background: #1e1e1e;
  color: white;
}

.send-button {
  background: blue;
  color: white;
  border: none;
  padding: 14px 24px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 20px;
}

.send-button:hover {
  background: darkblue;
}
.markdown-content {
  font-size: 15px;
  line-height: 1.8;
  color: #e0e0e0;
  word-wrap: break-word;
}

.markdown-content h1,
.markdown-content h2,
.markdown-content h3 {
  margin: 12px 0;
  font-weight: bold;
  color: #ffffff;
}

.markdown-content h1 {
  font-size: 20px;
  border-bottom: 2px solid #444;
  padding-bottom: 4px;
}

.markdown-content h2 {
  font-size: 18px;
  border-bottom: 1px solid #444;
  padding-bottom: 2px;
}

.markdown-content h3 {
  font-size: 16px;
}

.markdown-content p {
  margin: 10px 0;
}

.markdown-content ul {
  margin: 10px 0;
  padding-left: 20px;
}

.markdown-content li {
  margin-bottom: 8px;
}

.markdown-content code {
  background: #2d2d2d;
  color: #f8f8f2;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 14px;
}

.markdown-content pre {
  background: #1e1e1e;
  color: #f8f8f2;
  padding: 12px;
  border-radius: 8px;
  overflow-x: auto;
  font-family: monospace;
  font-size: 14px;
  margin: 12px 0;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.markdown-content blockquote {
  border-left: 4px solid #555;
  padding-left: 12px;
  margin: 12px 0;
  color: #aaa;
  font-style: italic;
  background: #1e1e1e;
  padding: 10px;
  border-radius: 4px;
}

.markdown-content a {
  color: #1e90ff;
  text-decoration: underline;
}

.markdown-content strong {
  font-weight: bold;
  color: #ffffff;
}

.markdown-content em {
  font-style: italic;
}

.markdown-content table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}

.markdown-content th,
.markdown-content td {
  border: 1px solid #555;
  padding: 8px;
  text-align: left;
}

.markdown-content th {
  background: #444;
  color: #ffffff;
}

.markdown-content td {
  background: #333;
  color: #ffffff;
}
.recommendations {
  display: flex;
  gap: 10px;
}



.recommendation.active {
  background: #1e90ff; /* Highlight color when active */
  color: white;
  font-weight: bold;
}

.recommendation:hover {
  background: #444;
}
/* Loader animation for typing */
.typing {
  display: flex;
  align-items: center;
  gap: 10px;
}

.dot-flashing {
  display: inline-block;
  position: relative;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background-color: #bbb;
  animation: dot-flashing 1.4s infinite ease-in-out both;
}

.dot-flashing::before,
.dot-flashing::after {
  content: "";
  display: inline-block;
  position: absolute;
  top: 0;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background-color: #bbb;
  animation: dot-flashing 1.4s infinite ease-in-out both;
}

.dot-flashing::before {
  left: -15px;
  animation-delay: -0.32s;
}

.dot-flashing::after {
  left: 15px;
  animation-delay: 0.32s;
}

@keyframes dot-flashing {
  0%,
  80%,
  100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}
</style>