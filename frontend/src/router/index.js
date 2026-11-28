import Vue from 'vue'
import VueRouter from 'vue-router'

import LoginPage from '@/components/LoginPage.vue'
import AdminBugTracker from '../components/admin/AdminBugTracker.vue'

import TeacherStudentPerformance from '../components/teacher/TeacherStudentPerformance.vue'
import CourseDashboard from '@/components/student/CourseDashboard.vue'
import CourseContent from '@/components/student/CourseContent.vue'
import GradedAssignment from '@/components/student/GradedAssignment.vue'
import PracticeAssignment from '@/components/student/PracticeAssignment.vue'
import ProgrammingEditor from '@/components/student/ProgrammingEditor.vue'
import SupportTicket from '@/components/student/SupportTicket.vue'
import ChatBot from '@/components/student/ChatBot.vue'
import ScheduleTask from '@/components/student/ScheduleTask.vue'


Vue.use(VueRouter)

const routes = [
  { path: '/', name: 'LoginPage', component: LoginPage },
  { path: '/admin/AdminBugTracker', name: 'AdminBugTracker', component: AdminBugTracker },
  { path: '/teacher/TeacherStudentPerformance', name: 'TeacherStudentPerformance', component: TeacherStudentPerformance },
  { path: '/student/CourseDashboard', name: 'CourseDashboard', component: CourseDashboard },
  { path: '/student/CourseContent', name: 'CourseContent', component: CourseContent },
  { path: '/student/GradedAssignment', name: 'GradedAssignment', component: GradedAssignment },
  { path: '/student/PracticeAssignment', name: 'PracticeAssignment', component: PracticeAssignment },
  { path: '/student/ChatBot', name: 'ChatBot', component: ChatBot },
  {
    path: '/student/GradedAssignment/:courseId',
    name: 'StudentGradedAssignment',
    component: GradedAssignment,
    props: route => ({
      courseId: Number(route.params.courseId)
    })
  },
  {
    path: '/student/PracticeAssignment/:courseId',
    name: 'StudentPracticeAssignment',
    component: PracticeAssignment,
    props: route => ({
      courseId: Number(route.params.courseId)
    })
  },
  { path: '/student/ProgrammingEditor', name: 'ProgrammingEditor', component: ProgrammingEditor },
  { path: '/student/SupportTicket', name: 'SupportTicket', component: SupportTicket },
  { path: '/student/ScheduleTask', name: 'ScheduleTask', component: ScheduleTask },
]

const router = new VueRouter({
  mode: 'history',
  base: process.env.BASE_URL,
  routes
})

// Add a global navigation guard
router.beforeEach((to, from, next) => {
  const publicPages = ['/']; // Pages that don't require authentication (e.g., LoginPage)
  const authRequired = !publicPages.includes(to.path); // Check if the route requires authentication
  const loggedIn = localStorage.getItem('token'); // Check if the user is logged in

  if (authRequired && !loggedIn) {
    // Redirect to login page if not authenticated
    return next('/');
  }

  next(); // Allow navigation if authenticated or accessing public pages
});

export default router