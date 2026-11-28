<template>
  <div>
    <div class="auth-header">
      <div class="auth-logo">
        <img src="@/assets/header-logo.png" alt="Acedemy" />
      </div>
      
    </div>
    
    <div class="auth-container">
      <div class="auth-left">
        <h1>Welcome to </h1>
        <h1>Acedemy!</h1>
      </div>
      <div class="auth-right">
        <div class="auth-box">
          <h2>Login</h2>
          <form @submit.prevent="handleLogin">
            <input type="email" v-model="username" placeholder="Email" required class="auth-input"/>
            <input type="password" v-model="password" placeholder="Password" required class="auth-input"/>
            <button type="button" class="auth-login-btn" @click="handleLogin">Login</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      username: '',
      password: ''
    };
  },
  methods: {
    async handleLogin() {
      try {
        const response = await fetch(`${this.$baseUrl}/api/verify-user`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            username: this.username,
            password: this.password,
          }),
        });

        if (response.ok) {
          const data = await response.json();
          console.log('Login successful!', data);
          
          // Store authentication data
          localStorage.setItem('token', data.token);
          localStorage.setItem('user_id', data.user_id);
          localStorage.setItem('username', this.username);
          localStorage.setItem('role', data.role);
          localStorage.setItem('course_id', data.course_id);
          localStorage.setItem('course_name', data.course_name);

          // Redirect based on role
          if (data.role === 'primary') {
            this.$router.push('/student/CourseDashboard');
          } else if (data.role === 'secondary') {
            this.$router.push('/teacher/TeacherStudentPerformance');
          } else if (data.role === 'tertiary') {
            this.$router.push('/admin/AdminBugTracker');
          }
        } else {
          console.error('Login failed.');
          alert('Invalid username or password');
        }
      } catch (error) {
        console.error('Error during login:', error);
        alert('An error occurred. Please try again later.');
      }
    },
  },
};
</script>

<style>
.auth-header {
  height: 60px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 15px;
  border-bottom: 1px solid #e0e0e0;
  background-color: white;
}

.auth-logo img {
  height: 40px;
  width: auto;
}

.auth-user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.auth-sign-up-btn {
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

.auth-sign-up-btn:hover {
  opacity: 0.9;
  background-color: #000;
}

.auth-container {
  display: flex;
  height: calc(100vh - 60px);
  font-family: Arial, sans-serif;
  overflow: hidden;
}

.auth-left {
  flex: 0.4;
  background: linear-gradient(to bottom, #232426, #0057A6);
  color: white;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  align-items: flex-start;
  text-align: left;
  padding: 40px;
}

.auth-left h1 {
  color: #F9FAFB;
  font-family: Poppins-regular;
  font-size: 60px;
  font-style: normal;
  font-weight: 400;
  line-height: 61.8px;
  margin-top: 20px;
}

.auth-right {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f8f9fa;
}

.auth-box {
  background: white;
  padding: 60px;
  border-radius: 8px;
  box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.1);
  width: 400px;
  text-align: center;
  border: 1px solid #e0e0e0;
}

.auth-box h2 {
  margin-bottom: 30px;
  font-size: 28px;
}

.auth-input {
  width: 100%;
  padding: 15px;
  margin: 15px 0;
  border: 1px solid #ccc;
  border-radius: 5px;
  font-size: 16px;
}

.auth-login-btn {
  width: 100%;
  padding: 15px;
  background: black;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-size: 16px;
  margin-top: 10px;
}

.auth-google-btn {
  width: 100%;
  padding: 15px;
  background: lightgray;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-size: 16px;
}

.auth-separator {
  margin: 15px 0;
  font-size: 14px;
  color: #777;
}
</style>
