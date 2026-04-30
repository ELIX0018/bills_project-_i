import axios from 'axios'

let getToken = null
let handleLogout = null

export const setupApiInterceptors = (store) => {
  getToken = () => store.token
  handleLogout = () => {
    store.logout()
    window.location.href = '/login'
  }
}

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use(
  (config) => {
    if (getToken) {
      const token = getToken()
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response) {
      if (error.response.status === 401 && handleLogout) {
        handleLogout()
      }
    }
    return Promise.reject(error)
  }
)

export default api
