<template>
  <div class="graded-app-container">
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
              <div class="std-dashboard-course-name">{{ courseName || 'LOADING COURSE...' }}</div>
            </div>
          </div>
          <div class="std-dashboard-user-info">
            <span class="std-dashboard-user-id">{{ username || '2XFXXXXXX' }}</span>
            <button class="std-dashboard-sign-out-btn" @click="signOut">SIGN OUT</button>
          </div>
        </div>
      </div>
      
      <div class="content-area">
        <div class="nav-menu">
          <div v-if="loading" class="loading-state">Loading Content...</div>
          <div v-else-if="error" class="error-state">{{ error }}</div>
          <div v-else>
            <div :class="['nav-item', { active: currentSection === 'introduction' }]" 
                 @click="currentSection = 'introduction'">
              Introduction
            </div>
            
            <div v-for="week in weekData" :key="week.id" class="nav-group">
              <div class="nav-item parent" @click="toggleWeek(week.id)">
                <span>Week {{ week.week_number }}</span>
                <span class="dropdown-arrow" :class="{ 'rotated': expandedWeeks[week.id] }">▼</span>
              </div>
              <div class="nav-submenu" v-if="expandedWeeks[week.id]">
                <div v-for="lecture in week.lectures" 
                     :key="lecture.id"
                     :class="['nav-subitem', { active: currentSection === lecture.section_id }]" 
                     @click="setCurrentSection(lecture.section_id)">
                  {{ lecture.title }}
                </div>
                <!-- Add Practice and Graded Assignment options -->
                <div :class="['nav-subitem', { active: currentSection === `week${week.week_number}_practice` }]" 
                     @click="navigateToAssignment('practice', week.week_number)">
                  Practice Assignment
                </div>
                <div :class="['nav-subitem', { active: currentSection === `week${week.week_number}_graded` }]" 
                     @click="navigateToAssignment('graded', week.week_number)">
                  Graded Assignment
                </div>
                <!-- Add Programming Assignment option -->
                <div :class="['nav-subitem', { active: currentSection === `week${week.week_number}_programming` }]" 
                     @click="navigateToProgrammingEditor(week.week_number)">
                  Programming Assignment
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="assignment-content">
          <div class="assignment-header">
            <h1 v-if="currentSection === 'introduction'">INTRODUCTION</h1>
            <h1 v-else>{{ getCurrentLectureTitle() }}</h1>
          </div>

          <!-- Course Content for Each Section -->
          <div class="section-content" v-if="currentSection === 'introduction'">
            <div class="content-block">
              <p>
                This course will cover the following basic concepts of Data Structures and Algorithms using Python:
              </p>
              <ul>
                <li>Asymptotic complexity, O() notation, sorting and searching algorithms</li>
                <li>Data structures: linked list, NumPy array, hashing, stack and queue</li>
                <li>Algorithms on graphs: exploration, connectivity, the shortest paths, directed acyclic graphs, spanning trees</li>
                <li>Data structures: heaps, union of disjoint sets, search trees</li>
                <li>Design techniques: greedy, divide and conquer, dynamic programming</li>
                <li>Pattern matching algorithms</li>
                <li>Linear programming, Intractability</li>
              </ul>
              <p><strong>Duration:</strong> 12 Weeks</p>
              <p><strong>Faculty:</strong> Prof. Madhavan Mukund, Director, Chennai Mathematical Institute</p>
              <p><strong>Course instructors:</strong></p>
              <ul>
                <li>Atul Pratap Singh</li>
                <li>S Satyanarayana</li>
              </ul>
              <p><strong>Reference books:</strong></p>
              <ul>
                <li>Algorithm Design, by Jon Kleinberg and Evá Tardos</li>
                <li>Introduction to Algorithms, by Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein</li>
                <li>Algorithms, by S. Dasgupta, C. H. Papadimitriou and U. V. Vazirani</li>
              </ul>
              <p>
                To know more about the course syllabus, instructors, and prescribed books, please click on the below tab:
                <a href="https://study.iitm.ac.in/ds/course_pages/BSCS2002.html" target="_blank">Course Details</a>
              </p>
              <p>
                <strong>Course-specific calendar:</strong> Please click on the below tab to view the Course Specific Calendar. This will have details about all the live sessions and any other events related to the course. Add it to your Google calendar to keep track so that you don't miss out on any important interactions.
              </p>
              <p><a href="#" target="_blank">Add this to your calendar</a></p>
            </div>
          </div>

          <div class="section-content" v-else-if="currentLecture">
            <div v-if="loading" class="loading-state">
              <div class="spinner"></div>
              Loading lecture content...
            </div>
            <div v-else-if="error" class="error-state">
              {{ error }}
            </div>
            <div v-else class="video-section">
              <div v-if="!currentLecture.video_url" class="video-error">
                No video available for this lecture
              </div>
              <div v-else class="video-wrapper">
                <iframe 
                  :src="currentLecture.video_url"
                  :title="currentLecture.title"
                  frameborder="0" 
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                  allowfullscreen
                ></iframe>
              </div>

              <div class="summarize-button-container">
                <div class="button-group">
                  <button class="summarize-btn" @click="toggleSummary">
                    {{ showSummary ? 'Hide Summary' : 'Show Summary' }}
                  </button>
                  <select v-model="selectedLanguage" class="language-select" @change="handleLanguageChange">
                    <option value="en">English</option>
                    <option v-for="lang in availableLanguages" :key="lang.code" :value="lang.code">
                      {{ lang.name }}
                    </option>
                  </select>
                  <button v-if="selectedLanguage !== 'en'" 
                          class="translate-btn" 
                          @click="translateTranscript"
                          :disabled="isTranslating">
                    {{ isTranslating ? 'Translating...' : 'Translate' }}
                  </button>
                </div>
              </div>

              <div class="video-info" v-if="showSummary">
                <h2>{{ currentLecture.title }}</h2>
                <div class="content-block">
                  <h3>Lecture Summary<span v-if="selectedLanguage !== 'en'"> ({{ getLanguageName(selectedLanguage) }})</span></h3>
                  <div v-if="isSummarizing" class="loading-translation">
                    <div class="spinner"></div>
                    <p>Summarizing the lecture...</p>
                  </div>
                  <div v-else-if="summaryError" class="translation-error">
                    <p>{{ summaryError }}</p>
                    <button @click="fetchSummary" class="retry-btn">Retry</button>
                  </div>
                  <p v-else-if="currentSummary" class="lecture-summary">{{ currentSummary }}</p>
                </div>
                <div class="content-block">
                  <h3>Full Transcript</h3>
                  <div v-if="isTranslating" class="loading-translation">
                    <div class="spinner"></div>
                    <p>Translating content to {{ getLanguageName(selectedLanguage) }}...</p>
                  </div>
                  <div v-else-if="translationError" class="translation-error">
                    <p>{{ translationError }}</p>
                    <button @click="translateTranscript" class="retry-btn">Retry</button>
                  </div>
                  <p v-else-if="translatedContent && selectedLanguage !== 'en'">{{ translatedContent }}</p>
                  <p v-else>{{ currentLecture.description || 'No description available' }}</p>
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
/* eslint-disable */
import axios from 'axios';

export default {
  name: 'CourseContent',
  data() {
    return {
      isSidebarCollapsed: true,
      currentSection: 'introduction',
      lectures: [],
      loading: false,
      error: null,
      weekData: [],
      expandedWeeks: {}, // Initialize as reactive object
      currentLecture: null,
      showSummary: false,
      selectedLanguage: 'en',
      translatedContent: null,
      isTranslating: false,
      translationError: null,
      summaries: {},          // cached summaries, keyed by "lectureId|language"
      isSummarizing: false,
      summaryError: null,
      availableLanguages: [],
      courseId: null,
      courseName: '',
      userId: '',
      username: '',
      practiceQuestions: {},  // Store PA questions by week
      gradedQuestions: {},    // Store GA questions by week
    };
  },
  computed: {
    currentSummary() {
      const key = this.currentLecture ? `${this.currentLecture.id}|${this.selectedLanguage}` : null;
      return key ? this.summaries[key] : null;
    }
  },
  created() {
    // Extract course ID from the route params
    this.courseId = this.$route.params.courseId;
    
    if (!this.courseId) {
      // If no courseId in route, check localStorage or redirect
      this.courseId = localStorage.getItem('currentCourseId');
      if (!this.courseId) {
        this.redirectToDashboard();
        return;
      }
    } else {
      // Store courseId in localStorage for persistence
      localStorage.setItem('currentCourseId', this.courseId);
    }
    
    // Get user information from localStorage or route
    this.userId = localStorage.getItem('userId') || this.$route.params.userId || '';
    this.username = localStorage.getItem('username') || '2XFXXXXXX';
    
    // Also check for course name in localStorage
    const storedCourseName = localStorage.getItem('courseName');
    if (storedCourseName) {
      this.courseName = storedCourseName;
    }
    
    // Fetch course details first, then fetch content
    this.fetchCourseDetails().then(() => {
      this.fetchWeekData();
      this.fetchLectures();
      this.fetchAvailableLanguages();
    });
  },
  methods: {
    toggleSidebar() {
      this.isSidebarCollapsed = !this.isSidebarCollapsed;
    },
    // Fixed toggleWeek method
    toggleWeek(weekId) {
      // Use Vue.set to ensure reactivity
      this.$set(this.expandedWeeks, weekId, !this.expandedWeeks[weekId]);
      console.log('Toggle week:', weekId, 'New state:', this.expandedWeeks[weekId]); // Debug log
    },
    async fetchLectures() {
      try {
        this.loading = true;
        this.error = null;
        const weekId = 1; // You can make this dynamic based on selected week
        
        const response = await axios.get(
          `${this.$baseUrl}/api/get-lecture/week/${weekId}`,
          { params: { courseId: this.courseId } }
        );
        
        if (response.data && Array.isArray(response.data)) {
          this.lectures = response.data;
        } else {
          throw new Error('Invalid response format');
        }
      } catch (err) {
        this.error = 'Failed to load lectures. Please try again later.';
        console.error('Error fetching lectures:', err);
      } finally {
        this.loading = false;
      }
    },
    async fetchWeekData() {
      try {
        this.loading = true;
        this.error = null;
        
        // Fetch lecture data
        const lectureResponse = await axios.get(`${this.$baseUrl}/api/get-lectures`, {
          params: { courseId: this.courseId }
        });

        if (lectureResponse.data) {
          this.weekData = this.organizeByWeek(lectureResponse.data);
          this.weekData.forEach(week => {
            this.$set(this.expandedWeeks, week.id, false);
          });

          // Fetch questions for each week
          for (const week of this.weekData) {
            try {
              const questionsResponse = await axios.get(
                `${this.$baseUrl}/api/mcq-questions/week/${week.week_number}`,
                { 
                  params: { 
                    courseId: this.courseId
                  }
                }
              );

              if (questionsResponse.data) {
                // Make sure the response data is an array
                const questions = Array.isArray(questionsResponse.data) ? 
                  questionsResponse.data : [];

                // Filter and map questions
                const practiceQuestions = questions
                  .filter(q => q.assignment_type === 'pa')
                  .map(q => this.formatQuestion(q));
                
                const gradedQuestions = questions
                  .filter(q => q.assignment_type === 'ga')
                  .map(q => this.formatQuestion(q));

                // Store questions using Vue.set for reactivity
                this.$set(this.practiceQuestions, week.week_number, practiceQuestions);
                this.$set(this.gradedQuestions, week.week_number, gradedQuestions);
              }
            } catch (err) {
              console.error(`Error fetching questions for week ${week.week_number}:`, err);
              // Continue with other weeks even if one fails
              continue;
            }
          }

          // Store in localStorage
          localStorage.setItem('practiceQuestions', JSON.stringify(this.practiceQuestions));
          localStorage.setItem('gradedQuestions', JSON.stringify(this.gradedQuestions));
        }
      } catch (err) {
        console.error('Error fetching week data:', err);
        this.error = 'Failed to load course structure. Please try again later.';
      } finally {
        this.loading = false;
      }
    },
    organizeByWeek(lectures) {
      const weekMap = {};
      lectures.forEach(lecture => {
        if (!weekMap[lecture.week_id]) {
          weekMap[lecture.week_id] = {
            id: lecture.week_id,
            week_number: lecture.week_id, 
            lectures: []
          };
        }
        weekMap[lecture.week_id].lectures.push({
          id: lecture.id,
          title: lecture.lecture_name, 
          section_id: `section_${lecture.id}`,
          video_url: lecture.video_url,
          description: lecture.transcript_content 
        });
      });
      
      // Debug logging
      console.log('Week Map:', weekMap);
      
      // Convert to array and sort by week number
      const sortedWeeks = Object.values(weekMap).sort((a, b) => a.week_number - b.week_number);
      
      // Re-number the weeks sequentially starting from 1
      sortedWeeks.forEach((week, index) => {
        week.week_number = index + 1;
      });
      
      console.log('Sorted Weeks with sequential numbering:', sortedWeeks);
      
      return sortedWeeks;
    },
    getCurrentLectureTitle() {
      if (!this.currentSection) return '';
      const lectureId = this.currentSection.split('_')[1];
      for (const week of this.weekData) {
        const lecture = week.lectures.find(l => l.id.toString() === lectureId);
        if (lecture) return lecture.title.toUpperCase();
      }
      return '';
    },
    async setCurrentSection(sectionId) {
      this.currentSection = sectionId;
      const lectureId = sectionId.split('_')[1];
      await this.fetchLectureDetails(lectureId);
    },
    async fetchLectureDetails(lectureId) {
      try {
        this.loading = true;
        this.error = null;
        console.log('Fetching lecture details for ID:', lectureId, 'in course:', this.courseId);
        
        const response = await axios.get(`${this.$baseUrl}/api/get-lecture/${lectureId}`, {
          params: { courseId: this.courseId }
        });
        console.log('Raw API Response:', response.data);
        
        if (response.data) {
          this.currentLecture = {
            id: response.data.id,
            title: response.data.lecture_name, // Changed from title to lecture_name
            description: response.data.transcript_content, // Changed from description to transcript_content
            video_url: this.formatVideoUrl(response.data.video_url)
          };
          
          console.log('Processed lecture data:', this.currentLecture);
          this.translatedContent = null;
          this.summaryError = null;
          if (this.showSummary) {
            this.fetchSummary();
          }
        } else {
          throw new Error('Invalid response data format');
        }
      } catch (err) {
        console.error('Error details:', err);
        this.error = `Failed to load lecture details: ${err.message}`;
        this.currentLecture = null;
      } finally {
        this.loading = false;
      }
    },
    // Add new helper method to format video URLs
    formatVideoUrl(url) {
      if (!url) return null;
      
      // Handle YouTube URLs
      if (url.includes('youtube.com/watch?v=')) {
        const videoId = url.split('v=')[1].split('&')[0];
        return `https://www.youtube.com/embed/${videoId}`;
      }
      
      return url;
    },
    formatQuestion(q) {
      return {
        id: q.id,
        text: q.question,
        mcq_options: q.mcq_options || [],
        options: q.mcq_options ? q.mcq_options.map(opt => opt.option) : [],
        selectedOption: null,
        correctOption: q.correct_option,
        week_id: q.week_id,
        lecture_id: q.lecture_id
      };
    },
    toggleSummary() {
      this.showSummary = !this.showSummary;
      if (this.showSummary) {
        this.fetchSummary();
      }
    },
    summaryKey() {
      return this.currentLecture ? `${this.currentLecture.id}|${this.selectedLanguage}` : null;
    },
    async fetchSummary() {
      const key = this.summaryKey();
      if (!key || !this.currentLecture.description || this.summaries[key]) {
        return;
      }
      this.isSummarizing = true;
      this.summaryError = null;
      try {
        const language = this.selectedLanguage === 'en' ? 'English' : this.getLanguageName(this.selectedLanguage);
        const response = await axios.post(`${this.$baseUrl}/api/lecture-summary`, {
          transcript: this.currentLecture.description,
          language
        }, { timeout: 120000 });
        this.$set(this.summaries, key, response.data.summary);
      } catch (err) {
        console.error('Summary error:', err);
        this.summaryError = 'Failed to summarize this lecture. Please try again.';
      } finally {
        this.isSummarizing = false;
      }
    },
    handleLanguageChange() {
      // Reset translated content when language changes
      this.translatedContent = null;
      this.translationError = null;
      this.summaryError = null;
      if (this.showSummary) {
        this.fetchSummary();
      }
      
      // If going back to English, no need to translate
      if (this.selectedLanguage === 'en') {
        return;
      }
      
      // Auto-translate if summary is already showing
      if (this.showSummary) {
        this.translateTranscript();
      }
    },
    async translateTranscript() {
      if (!this.currentLecture || !this.currentLecture.description || this.selectedLanguage === 'en') {
        return;
      }
      
      this.isTranslating = true;
      this.translationError = null;
      
      try {
        const response = await axios.post(`${this.$baseUrl}/api/mtt-summarizer`, {
          transcript: this.currentLecture.description,
          target_language: this.getLanguageName(this.selectedLanguage)
        });
        
        if (response.data && response.data.translated_content) {
          this.translatedContent = response.data.translated_content;
        } else {
          throw new Error('Invalid translation response');
        }
      } catch (err) {
        console.error('Translation error:', err);
        this.translationError = 'Failed to translate content. Please try again.';
        this.translatedContent = null;
      } finally {
        this.isTranslating = false;
      }
    },
    async fetchAvailableLanguages() {
      try {
        // Fetch the available languages from the backend
        const response = await axios.get(`${this.$baseUrl}/api/languages`);
        
        if (response.data && Array.isArray(response.data.languages)) {
          this.availableLanguages = response.data.languages;
        } else {
          // Fallback to default languages if API fails to return proper format
          this.availableLanguages = [
          {"code": "hi", "name": "Hindi"},
          {"code": "bn", "name": "Bengali"},
          {"code": "te", "name": "Telugu"},
          {"code": "ta", "name": "Tamil"},
          {"code": "mr", "name": "Marathi"},
          {"code": "gu", "name": "Gujarati"},
          {"code": "kn", "name": "Kannada"},
          {"code": "ml", "name": "Malayalam"},
          ];
        }
      } catch (err) {
        console.error('Error fetching available languages:', err);
        // Provide default languages if API call fails
        this.availableLanguages = [
        {"code": "hi", "name": "Hindi"},
        {"code": "bn", "name": "Bengali"},
        {"code": "te", "name": "Telugu"},
        {"code": "ta", "name": "Tamil"},
        {"code": "mr", "name": "Marathi"},
        {"code": "gu", "name": "Gujarati"},
        {"code": "kn", "name": "Kannada"},
        {"code": "ml", "name": "Malayalam"},
        ];
      }
    },
    
    getLanguageName(code) {
      if (code === 'en') return 'English';
      
      // Find the language in our availableLanguages list
      const language = this.availableLanguages.find(lang => lang.code === code);
      return language ? language.name : code;
    },
    async fetchCourseDetails() {
      try {
        this.loading = true;
        this.error = null;
        
        // Make API call to get course details
        const response = await axios.get(`${this.$baseUrl}/api/courses/${this.courseId}`);
        
        if (response.data) {
          // Only update the course name if we get a valid response
          if (response.data.course_name) {
            this.courseName = response.data.course_name;
            localStorage.setItem('courseName', this.courseName);
            console.log('Updated course name from API:', this.courseName);
          } else {
            console.log('API response missing course_name field');
          }
          
          // If the response includes user info, update that too
          if (response.data.user && response.data.user.username) {
            this.username = response.data.user.username;
            localStorage.setItem('username', this.username);
          }
        } else {
          throw new Error('Invalid course data format');
        }
      } catch (err) {
        console.error('Error fetching course details:', err);
        // If API fails but we have a stored course name, don't override it
        if (!this.courseName) {
          this.courseName = localStorage.getItem('courseName') || 'JAVA PROGRAMMING';
          console.log('Using fallback course name:', this.courseName);
        }
      } finally {
        this.loading = false;
      }
    },
    // You can add this method to update the username when needed
    setUsername(newUsername) {
      this.username = newUsername;
      localStorage.setItem('username', this.username);
    },
    // Add this method right after setUsername
    setCourseName(newCourseName) {
      this.courseName = newCourseName;
      localStorage.setItem('courseName', this.courseName);
    },
    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    },
    navigateToAssignment(type, weekNumber) {
      // Pass the pre-fetched questions through route
      const questions = type === 'practice' ? 
        this.practiceQuestions[weekNumber] : 
        this.gradedQuestions[weekNumber];

      const routeName = type === 'practice' ? 'PracticeAssignment' : 'GradedAssignment';
      
      this.$router.push({
        name: routeName,
        params: { 
          courseId: this.courseId,
          weekNumber: weekNumber
        },
        state: { questions } // Pass questions through route state
      });
    },
    navigateToProgrammingEditor(weekNumber) {
  this.$router.push({
    name: 'ProgrammingEditor',
    params: { 
      courseId: this.courseId,
      weekNumber: weekNumber
    }
  });
},
    redirectToDashboard() {
      this.$router.push('/student/CourseDashboard');
    }
  }
};
</script>

<style scoped>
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

.content-area {
  display: flex;
  flex: 1;
  overflow: hidden;
  height: calc(100vh - 65px);
}

.nav-menu {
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

.nav-item:hover {
  background: #eee;
}

.nav-item.active {
  background: #1a73e8;
  color: white;
  font-weight: bold;
}

.nav-item.parent {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dropdown-arrow {
  font-size: 12px;
  transition: transform 0.3s ease;
  display: inline-block;
}

.dropdown-arrow.rotated {
  transform: rotate(180deg);
}

.nav-submenu {
  margin-left: 15px;
  transition: all 0.3s ease;
  overflow: hidden;
  text-align: left; /* Ensure text is left-aligned */
}

.nav-subitem {
  padding: 8px 10px;
  cursor: pointer;
  font-size: 0.9em;
  color: #666;
  border-radius: 4px;
  transition: all 0.2s ease;
  text-align: left; /* Ensure text is left-aligned */
}

.nav-subitem:hover {
  background: #eee;
}

.nav-subitem.active {
  background: #1a73e8;
  color: white;
}

.assignment-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  height: 100%;
  text-align: left;
  background-color: #fdfafa; 
  border-radius: 8px; 
}

.assignment-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 20px;
}

.section-content {
  padding: 30px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  max-width: 1200px;
  margin: 0 auto;
}

.video-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.video-wrapper {
  position: relative;
  padding-bottom: 56.25%; /* 16:9 Aspect Ratio */
  height: 0;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.video-wrapper iframe {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  border: none;
}

.video-info {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.content-block {
  margin-top: 20px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  border-left: 4px solid #1a73e8;
}

.content-block h3 {
  color: #1a73e8;
  margin-bottom: 10px;
}

.content-block p {
  line-height: 1.6;
  color: #444;
}

.video-container {
  margin: 20px 0;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.video-container iframe {
  display: block;
}

/* Remove the video-resources related styles */
.video-resources,
.video-resources h4,
.video-resources ul,
.video-resources li,
.video-resources a,
.video-resources a:hover {
  display: none;
}

.summarize-button-container {
  margin: 20px 0;
  padding-left: 20px;
}

.button-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.language-select {
  padding: 10px;
  border: 1px solid #1a73e8;
  border-radius: 4px;
  background-color: white;
  color: #1a73e8;
  font-weight: 500;
  cursor: pointer;
  outline: none;
  transition: all 0.2s ease;
  max-width: 150px; /* Add this to prevent dropdown from being too wide */
}

.language-select:hover {
  border-color: #1557b0;
  color: #1557b0;
}

.summarize-btn {
  padding: 10px 24px;
  background-color: #1a73e8;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s ease;
}

.summarize-btn:hover {
  background-color: #1557b0;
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

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #1a73e8;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 20px auto;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.video-error {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 300px;
  background: #f8f9fa;
  border: 2px dashed #ddd;
  color: #721c24;
  font-weight: bold;
  border-radius: 8px;
  margin-bottom: 20px;
}

.debug-info {
  margin-top: 20px;
  padding: 10px;
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-family: monospace;
  white-space: pre-wrap;
  font-size: 12px;
}

.translate-btn {
  padding: 10px 24px;
  background-color: #4caf50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s ease;
}

.translate-btn:hover {
  background-color: #388e3c;
}

.translate-btn:disabled {
  background-color: #9e9e9e;
  cursor: not-allowed;
}

.loading-translation {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
}

.translation-error {
  padding: 15px;
  background-color: #ffebee;
  border-left: 4px solid #f44336;
  margin-bottom: 15px;
  border-radius: 4px;
}

.retry-btn {
  margin-top: 10px;
  padding: 5px 15px;
  background-color: #f44336;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.retry-btn:hover {
  background-color: #d32f2f;
}

/* Add styling for the optgroup */
optgroup {
  font-weight: bold;
  font-style: normal;
  color: #555;
  background-color: #f5f5f5;
}

.lecture-summary {
  white-space: pre-line;
  line-height: 1.6;
}
</style>
