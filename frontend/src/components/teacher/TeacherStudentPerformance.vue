<template>
  <div class="dashboard-container">
    <!-- New Header Section -->
    <div class="header">
      <div class="logo">
        <img src="@/assets/header-logo.png" alt="Acedemy" />
      </div>
      <div class="user-info">
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="profile-icon"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
        <span class="user-id">{{ username || 'CS2XXX' }}</span>
        <button class="sign-out-btn" @click="signOut">SIGN OUT</button>
      </div>
    </div>

    <div class="content-banner">
      <h1>STUDENT'S PERFORMANCE</h1>
      <div class="ai-toggle">
        <div class="course-selector">
          <span class="course-label">Select Course:</span>
          <select v-model="selectedCourseId" @change="handleCourseChange" :disabled="loadingCourses" class="course-dropdown">
            <option v-if="loadingCourses" value="">Loading courses...</option>
            <option v-else-if="courses.length === 0" value="">No courses available</option>
            <option v-for="course in courses" :key="course.id" :value="course.id">
              {{ course.course_name }}
            </option>
          </select>
        </div>
      </div>
    </div>

    <main class="content">
      <section class="stats">
        <div class="stat-card" :class="{ 'loading': loadingStats }">
          <div v-if="loadingStats" class="stat-loading">Loading...</div>
          <template v-else>
            <div class="stat-value">{{ assignmentScoreAvg }}%</div>
            <div class="stat-title">Average Assignment Score</div>
            <div class="stat-footer" @click="showDetailedReport('assignment')">View report</div>
          </template>
        </div>
        <div class="stat-card" :class="{ 'loading': loadingStats }">
          <div v-if="loadingStats" class="stat-loading">Loading...</div>
          <template v-else>
            <div class="stat-value">{{ programmingScoreAvg }}%</div>
            <div class="stat-title">Average Programming Score</div>
            <div class="stat-footer" @click="showDetailedReport('programming')">View report</div>
          </template>
        </div>
        <div class="stat-card" :class="{ 'loading': loadingStats }">
          <div v-if="loadingStats" class="stat-loading">Loading...</div>
          <template v-else>
            <div class="stat-value">{{ overallProgressAvg }}%</div>
            <div class="stat-title">Overall Progress</div>
            <div class="stat-footer" @click="showDetailedReport('overall')">View report</div>
          </template>
        </div>
      </section>
      
      <div class="charts-container">
        <section class="chart-container">
          <h3>Student's Average Weekly Activity</h3>
          <canvas ref="barChart"></canvas>
        </section>

        <section class="chart-container">
          <h3>Total No. of Student's Mistakes per Questions</h3>
          <div class="week-selector">
            <label for="weekSelector">Select Week: </label>
            <select id="weekSelector" v-model="selectedWeek" @change="fetchWrongAnswersData" class="week-dropdown">
              <option value="1">Week 1</option>
            </select>
          </div>
          <canvas ref="wrongAnswersChart"></canvas>
        </section>
      </div>

      <!-- Common Mistakes Component -->
      <section class="common-mistakes">
        <h3>Common Mistakes Analysis</h3>
        <div class="week-selector" style="margin-bottom: 20px;">
          <label for="mistakesWeekSelector">Week: </label>
          <select id="mistakesWeekSelector" v-model="selectedWeek" @change="fetchWrongAnswersData" class="week-dropdown">
            <option value="1">Week 1</option>
          </select>
        </div>
        
        <div class="mistakes-container" :class="{ 'loading': loadingMistakes }">
          <div v-if="loadingMistakes" class="loading-indicator">Loading mistakes data...</div>
          <div v-else-if="commonMistakes.length === 0" class="no-data">No common mistakes data available for this week.</div>
          <div v-else class="mistakes-list">
            <div v-for="(mistake, index) in commonMistakes.slice(0, 3)" :key="index" class="mistake-item">
              <div class="mistake-header">
                <div class="mistake-title">
                  <span class="concept-label">Core Concept:</span>
                  <span class="concept-name">{{ extractConceptName(mistake.description) }}</span>
                </div>
                <span class="frequency">{{ mistake.frequency }}</span>
              </div>
              <div class="mistake-content">
                <div class="questions-affected">
                  <span class="label">Question(s):</span>
                  <span class="question-badge">Q{{ mistake.questionId }}</span>
                </div>
              </div>
            </div>
          </div>
          </div>
      </section>

      <!-- Add error message display -->
      <div v-if="error" class="error-message">
        {{ error }}
      </div>
    </main>
  </div>
</template>

<script>
import Chart from 'chart.js/auto';
import axios from 'axios';

export default {
  data() {
    return {
      barChart: null,
      wrongAnswersChart: null,
      loadingStats: true,
      error: null,
      assignmentScoreAvg: '',
      programmingScoreAvg: '',
      overallProgressAvg: '',
      weeklyData: [],
      weeklyScores: [0, 0, 0, 0], // Initialize with zeros for weeks 1-4
      currentCourseId: null,
      username: '',
      courses: [],
      loadingCourses: true,
      selectedCourseId: '',
      selectedWeek: 1, // Default to week 1 and make it unchangeable
      wrongAnswersData: {
        labels: [],
        values: []
      },
      loadingMistakes: false,
      commonMistakes: [],
      user_id : localStorage.getItem('user_id') || null,
    };
  },
  
  methods: {
    // Function to fetch courses from the database
    async fetchCourses() {
      try {
        this.loadingCourses = true;
        
        // Make an API call to get all courses
        const response = await axios.get(`${this.$baseUrl}/api/courses/500`);
        
        if (response.data && Array.isArray(response.data)) {
          this.courses = response.data;
          
          // If there are no courses available, add default DSA and PDSA courses
          if (this.courses.length === 0) {
            this.courses = [
              { id: 1, course_name: "DSA" },
            ];
          }
          
          // Set default selected course if available
          if (this.courses.length > 0) {
            // Try to load from localStorage first
            const savedCourseId = localStorage.getItem('currentCourseId');
            
            if (savedCourseId && this.courses.some(course => course.id.toString() === savedCourseId)) {
              this.selectedCourseId = savedCourseId;
            } else {
              // Otherwise use the first course
              this.selectedCourseId = this.courses[0].id.toString();
              localStorage.setItem('currentCourseId', this.selectedCourseId);
            }
            
            this.currentCourseId = this.selectedCourseId;
          }
        }
      } catch (err) {
        console.error('Error fetching courses:', err);
        // Fallback to hardcoded courses
        this.courses = [
          { id: 1, course_name: "DSA" },
        ];
        
        // Set first course as default
        this.selectedCourseId = '1';
        this.currentCourseId = '1';
        localStorage.setItem('currentCourseId', '1');
      } finally {
        this.loadingCourses = false;
      }
    },

    // Function to handle course change
    async handleCourseChange() {
      if (this.selectedCourseId) {
        localStorage.setItem('currentCourseId', this.selectedCourseId);
        this.currentCourseId = this.selectedCourseId;
        
        // Reset the data
        this.assignmentScoreAvg = '0';
        this.programmingScoreAvg = '0';
        this.overallProgressAvg = '0';
        this.weeklyData = [];
        
        // Fetch performance data for the new course
        this.fetchStudentPerformance();
      }
    },

    // Function to fetch student performance data
    async fetchStudentPerformance() {
      try {
        this.loadingStats = true;
        this.error = null;
        
        if (!this.currentCourseId) {
          this.currentCourseId = localStorage.getItem('currentCourseId') || this.selectedCourseId;
        }
        
        if (!this.currentCourseId) {
          throw new Error('No course selected');
        }
        
        this.weeklyScores = [0, 0, 0, 0];
        
        const weekIds = [1, 2, 3, 4];
        let totalCorrectResponses = 0;
        let totalResponses = 0;
        console.log('Starting to fetch performance data for weeks:', weekIds);
        
        this.weeklyData = [];
        
        for (const weekId of weekIds) {
          try {
            const response = await axios.get(`${this.$baseUrl}/api/responses/${weekId}`);
            console.log(`Week ${weekId} data:`, response.data);
            
            if (response.data && response.data.questions) {
              let weekCorrectResponses = 0;
              let weekTotalResponses = 0;
              
              response.data.questions.forEach(question => {
                const responses = question.student_responses || [];
                responses.forEach(response => {
                  weekTotalResponses++;
                  totalResponses++;
                  // Compare selected option with correct option
                  if (response.selected_option_id === question.correct_option) {
                    weekCorrectResponses++;
                    totalCorrectResponses++;
                  }
                });
              });
              
              if (weekTotalResponses > 0) {
                const weekScorePercentage = Math.round((weekCorrectResponses / weekTotalResponses) * 100);
                this.weeklyScores[weekId - 1] = weekScorePercentage;
                
                this.weeklyData.push({
                  week: `Week ${weekId}`,
                  score: weekScorePercentage,
                  responseCount: weekTotalResponses,
                  correctAnswers: weekCorrectResponses
                });
              } else {
                this.weeklyScores[weekId - 1] = 0;
                this.weeklyData.push({
                  week: `Week ${weekId}`,
                  score: 0,
                  responseCount: 0,
                  correctAnswers: 0
                });
              }
            }
          } catch (weekError) {
            if (weekError.response && weekError.response.status === 404) {
              console.log(`No data available for week ${weekId}`);
              this.weeklyData.push({
                week: `Week ${weekId}`,
                score: 0,
                responseCount: 0,
                correctAnswers: 0
              });
            } else {
              console.error(`Error fetching week ${weekId} data:`, weekError);
            }
          }
        }
        
        if (totalResponses > 0) {
          this.assignmentScoreAvg = Math.round((totalCorrectResponses / totalResponses) * 100);
          this.programmingScoreAvg = Math.round(this.assignmentScoreAvg * 0.85);
          this.overallProgressAvg = Math.round((Number(this.assignmentScoreAvg) + Number(this.programmingScoreAvg)) / 2);
        } else {
          this.assignmentScoreAvg = 0;
          this.programmingScoreAvg = 0;
          this.overallProgressAvg = 0;
        }
        
        this.updateActivityChart();
        
      } catch (err) {
        console.error('Error fetching student performance:', err);
        this.error = 'Failed to load student performance data. Please try again.';
        
        this.assignmentScoreAvg = '0';
        this.programmingScoreAvg = '0';
        this.overallProgressAvg = '0';
      } finally {
        this.loadingStats = false;
      }
    },
    
    // Fetch wrong answers data for the selected week
    async fetchWrongAnswersData() {
      try {
        this.loadingMistakes = true;
        // Get wrong answers data from backend
        const response = await axios.get(`${this.$baseUrl}/api/wrong-answers/${this.selectedWeek}`);
        console.log('Wrong answers data:', response.data);

        if (response.data && response.data.questions) {
          this.wrongAnswersData.labels = [];
          this.wrongAnswersData.values = [];
          this.commonMistakes = [];

          // Get questions with wrong answers from the response
          const questionsWithWrongAnswers = response.data.questions;

          // Sort questions by ID for the chart
          const sortedQuestions = [...questionsWithWrongAnswers].sort((a, b) => 
            a.question_id - b.question_id
          );

          // Process all questions for the chart in order
          sortedQuestions.forEach(question => {
            this.wrongAnswersData.labels.push(`Q${question.question_id}`);
            this.wrongAnswersData.values.push(question.wrong_answers);
          });

          // Get questions details for concept identification
          const questionsResponse = await axios.get(`${this.$baseUrl}/api/mcq-questions/week/${this.selectedWeek}`);
          const questionsMap = new Map(
            questionsResponse.data.map(q => [q.id, q])
          );

          // Get top 3 questions with most wrong answers
          const topThreeQuestions = [...questionsWithWrongAnswers]
            .sort((a, b) => b.wrong_answers - a.wrong_answers)
            .slice(0, 3);

          // Process top 3 questions for concept identification
          const conceptPromises = topThreeQuestions.map(async (question) => {
            try {
              const questionDetails = questionsMap.get(question.question_id);
              if (!questionDetails) return null;

              const conceptData = {
                assignment_question: questionDetails.question,
                correct_answer: questionDetails.correct_option.toString()
              };

              console.log('Sending concept identification request:', conceptData);

              const conceptResponse = await axios.post(
                `${this.$baseUrl}/api/identify-concept`,
                conceptData,
                {
                  headers: {
                    'Content-Type': 'application/json'
                  }
                }
              );

              if (conceptResponse.data && conceptResponse.data.core_concept) {
                return {
                  questionId: question.question_id,
                  frequency: `${question.wrong_answers}/${question.total_responses}`,
                  description: conceptResponse.data.core_concept
                };
              }
            } catch (error) {
              console.error('Error in concept identification:', error);
              return null;
            }
          });

          const identifiedConcepts = await Promise.all(conceptPromises);
          
          this.commonMistakes = identifiedConcepts
            .filter(concept => concept !== null)
            .sort((a, b) => {
              const [aWrong] = a.frequency.split('/').map(Number);
              const [bWrong] = b.frequency.split('/').map(Number);
              return bWrong - aWrong;
            });

          this.updateWrongAnswersChart();
        }
      } catch (err) {
        console.error('Error fetching wrong answers data:', err);
        this.error = 'Failed to load wrong answers data. Please try again.';
      } finally {
        this.loadingMistakes = false;
      }
    },
    
    // Update wrong answers chart with fetched data
    updateWrongAnswersChart() {
      // Destroy existing chart if it exists
      if (this.wrongAnswersChart) {
        this.wrongAnswersChart.destroy();
        this.wrongAnswersChart = null;
      }
      
      // Create default empty data if no data available
      const labels = this.wrongAnswersData.labels.length ? this.wrongAnswersData.labels : ['No Data'];
      const values = this.wrongAnswersData.values.length ? this.wrongAnswersData.values : [0];
      
      if (this.$refs.wrongAnswersChart) {
        this.wrongAnswersChart = new Chart(this.$refs.wrongAnswersChart, {
          type: 'bar',
          data: {
            labels: labels,
            datasets: [{
              label: 'Total Wrong Answers',
              data: values,
              backgroundColor: 'rgba(54, 162, 235, 0.7)',  // Changed to blue shade
              borderColor: 'rgba(54, 162, 235, 1)',        // Changed to blue shade
              borderWidth: 1,
              borderRadius: 4,
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: true,
            aspectRatio: 2.5,
            plugins: {
              legend: {
                display: false,
              },
              tooltip: {
                callbacks: {
                  label: function(context) {
                    return `Wrong Answers: ${context.raw}`;
                  }
                }
              },
              title: {
                display: false,
              },
            },
            scales: {
              y: {
                beginAtZero: true,
                ticks: {
                  precision: 0, // Show only integer values
                  font: {
                    family: 'Arial',
                    size: 12
                  },
                  color: '#666'
                },
                grid: {
                  display: false,
                },
                title: {
                  display: true,
                  text: 'Number of Wrong Answers',
                  color: '#666',
                  font: {
                    family: 'Arial',
                    size: 12,
                    weight: 'bold'
                  }
                }
              },
              x: {
                grid: {
                  display: false,
                },
                ticks: {
                  font: {
                    family: 'Arial',
                    size: 12
                  },
                  color: '#666',
                },
                title: {
                  display: true,
                  text: 'Question Number',
                  color: '#666',
                  font: {
                    family: 'Arial',
                    size: 12,
                    weight: 'bold'
                  }
                }
              }
            }
          }
        });
      }
    },
    
    // Update chart with real data from API
    updateActivityChart() {
      // Create standard week labels
      const labels = ['Week 1', 'Week 2', 'Week 3', 'Week 4'];
      
      // Use our weekly scores array that's already populated or has zeros
      const scores = this.weeklyScores;
      
      // Destroy the existing chart if it exists to prevent the "Canvas is already in use" error
      if (this.barChart) {
        this.barChart.destroy();
        this.barChart = null;
      }
      
      if (this.$refs.barChart) {
        this.barChart = new Chart(this.$refs.barChart, {
          type: 'bar',
          data: {
            labels: labels,
            datasets: [{
              label: 'Weekly Score (%)',
              data: scores,
              backgroundColor: 'rgba(178, 34, 34, 0.8)',
              borderColor: 'rgba(178, 34, 34, 1)',
              borderWidth: 1,
              borderRadius: 4,
            }],
          },
          options: {
            responsive: true,
            maintainAspectRatio: true,
            aspectRatio: 2.5,
            plugins: {
              legend: {
                display: false,
              },
              tooltip: {
                callbacks: {
                  label: function(context) {
                    return `Score: ${context.raw}%`;
                  }
                }
              },
              title: {
                display: false,
              },
            },
            scales: {
              y: {
                beginAtZero: true,
                max: 100,
                grid: {
                  display: false,
                },
                ticks: {
                  font: {
                    family: 'Arial',
                    size: 12
                  },
                  color: '#666',
                  callback: function(value) {
                    return value + '%';
                  }
                }
              },
              x: {
                grid: {
                  display: false,
                },
                ticks: {
                  font: {
                    family: 'Arial',
                    size: 12
                  },
                  color: '#666',
                }
              }
            }
          }
        });
      }
    },

    showDetailedReport(reportType) {
      alert(`Showing detailed ${reportType} report. This feature is coming soon.`);
    },

    signOut() {
      // Clear all auth data from localStorage
      localStorage.clear();
      // Navigate to login page
      this.$router.push('/');
    },

    // Add this new method
    extractConceptName(description) {
      // Remove "Core Concept: " prefix if it exists
      return description.replace(/^Core Concept:\s*/i, '').split('.')[0];
    },
  },
  
  beforeDestroy() {
    // Clean up the charts when component is destroyed
    if (this.barChart) {
      this.barChart.destroy();
    }
    if (this.wrongAnswersChart) {
      this.wrongAnswersChart.destroy();
    }
  },
  
  created() {
    // Get username from localStorage or use default
    this.username = localStorage.getItem('username') || 'CS2XXX';
  },
  
  mounted() {
    // First fetch courses, then fetch performance data
    this.fetchCourses().then(() => {
      if (this.currentCourseId) {
        this.fetchStudentPerformance();
        this.fetchWrongAnswersData();
      }
    });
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

.dashboard-container {
  height: 100vh;
  overflow: hidden;
  background-color: #f9f9f9;
  display: grid;
  grid-template-areas:
    "header header"
    "banner banner"
    "main main";
  grid-template-rows: 60px 60px 1fr;
  grid-template-columns: 1fr;
}

.header {
  grid-area: header;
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

.user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-id {
  color: #333;
}

.sign-out-btn {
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

.sign-out-btn:hover {
  opacity: 0.9;
  background-color: #000;
}

.content-banner {
  grid-area: banner;
  height: 60px;
  background-color: #b22222;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.content-banner h1 {
  font-size: 18px;
  letter-spacing: 0.5px;
  font-weight: bold;
}

.menu-toggle {
  color: white;
  cursor: pointer;
}

.stats {
  display: flex;
  gap: 20px;
  padding: 20px;
  justify-content: center;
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
  position: relative;
}

.stat-card.loading {
  background-color: #f5f5f5;
  min-height: 150px;
}

.stat-loading {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #666;
  font-size: 16px;
}

.error-message {
  background-color: #fff3f3;
  border: 1px solid #ffcdd2;
  border-radius: 8px;
  color: #b71c1c;
  padding: 15px;
  margin: 20px;
  text-align: center;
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

.content {
  grid-area: main;
  overflow-y: auto;
  height: calc(100vh - 120px); 
  padding: 20px;
}

.charts-container {
  display: flex;
  flex-direction: row;
  gap: 20px;
  margin-top: 20px;
  width: 100%;
}

.chart-container {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  height: 400px;
  width: 48%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
}

.chart-container h3 {
  font-size: 18px;
  color: #333;
  margin-bottom: 20px;
  letter-spacing: 0.5px;
  font-weight: bold;
  text-align: center;
}

.week-selector {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 15px;
}

.week-dropdown {
  margin-left: 10px;
  padding: 5px 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background-color: white;
  font-size: 14px;
}

.profile-icon {
  color: #333;
  width: 24px;
  height: 24px;
}

.ai-toggle {
  display: flex;
  align-items: center;
}

.course-selector {
  display: flex;
  align-items: center;
  background-color: rgba(255, 255, 255, 0.15);
  border-radius: 4px;
  padding: 5px 10px;
  margin-right: 10px;
}

.course-dropdown {
  background: transparent;
  color: white;
  border: none;
  padding: 5px 25px 5px 5px;
  font-size: 14px;
  cursor: pointer;
  appearance: none;
  -webkit-appearance: none;
  -moz-appearance: none;
  outline: none;
  width: 180px;
}

.course-dropdown option {
  background-color: #fff;
  color: #333;
}

.course-selector svg {
  color: white;
  margin-left: 8px;
}

.course-label {
  color: white;
  font-size: 14px;
  margin-right: 8px;
}

.course-dropdown {
  background: transparent;
  color: white;
  border: none;
  padding: 5px 25px 5px 5px;
  font-size: 14px;
  cursor: pointer;
  appearance: none;
  -webkit-appearance: none;
  -moz-appearance: none;
  outline: none;
  width: 120px;
  font-weight: bold;
}

.course-dropdown option {
  background-color: #fff;
  color: #333;
  font-weight: normal;
}

/* Common Mistakes Section Styles */
.common-mistakes {
  background: white;
  padding: 25px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  margin: 30px auto;
  width: 90%;
  max-width: 1200px;
}

.common-mistakes h3 {
  font-size: 20px;
  color: #333;
  margin-bottom: 20px;
  letter-spacing: 0.5px;
  font-weight: bold;
  text-align: center;
}

.mistakes-container {
  position: relative;
  min-height: 200px;
}

.mistakes-container.loading {
  display: flex;
  justify-content: center;
  align-items: center;
}

.loading-indicator {
  color: #666;
  font-size: 16px;
}

.no-data {
  text-align: center;
  color: #666;
  font-style: italic;
  padding: 20px;
}

.mistakes-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.mistake-item {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 15px;
  background-color: #f9f9f9;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.mistake-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.mistake-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid #eeeeee;
}

.mistake-title {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.concept-label {
  font-size: 12px;
  color: #666;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.concept-name {
  font-weight: bold;
  color: #b22222;
  font-size: 16px;
}

.question-number {
  font-weight: bold;
  color: #b22222;
}

.frequency {
  color: #666;
  font-size: 14px;
}

.questions-affected {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.questions-affected .label {
  font-size: 14px;
  color: #666;
}

.question-badge {
  background-color: #b22222;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: bold;
}

.mistake-content {
  color: #333;
}

.mistake-description {
  margin-bottom: 10px;
  line-height: 1.4;
}

.suggestion-header {
  font-weight: bold;
  margin-bottom: 4px;
  color: #333;
}

.mistake-suggestion {
  background-color: #fff3dc;
  padding: 12px;
  border-radius: 6px;
  margin-top: 12px;
}

.mistake-suggestion p {
  color: #666;
  font-size: 14px;
  line-height: 1.4;
}

@media (max-width: 768px) {
  .mistakes-list {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 1200px) {
  .charts-container {
    flex-direction: column;
  }
  
  .chart-container {
    width: 80%;
    max-width: 900px;
  }
}
</style>
