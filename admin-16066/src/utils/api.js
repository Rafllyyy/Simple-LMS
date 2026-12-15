import { clearSession, getToken } from '@/utils/session'

const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'
).replace(/\/$/, '')

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request(path, { method = 'GET', body, auth = true } = {}) {
  const headers = {}
  const token = getToken()
  if (auth && token) headers.Authorization = `Token ${token}`

  let payload = body
  if (body && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch(`${BASE_URL}${path}`, { method, headers, body: payload })
  } catch {
    throw new ApiError(
      'Tidak bisa terhubung ke server. Pastikan backend Django berjalan di port 8000.',
      0,
    )
  }

  const contentType = response.headers.get('content-type') || ''
  const data = contentType.includes('application/json')
    ? await response.json().catch(() => null)
    : null

  if (!response.ok) {
    if (response.status === 401 && auth) {
      clearSession()
      if (window.location.pathname !== '/') window.location.assign('/')
    }
    const message =
      data?.detail ||
      data?.message ||
      (typeof data === 'object' && data ? Object.values(data).flat().join(' ') : '') ||
      `Permintaan gagal (${response.status}).`
    throw new ApiError(message, response.status)
  }
  return data
}

export const api = {
  login: (username, password) =>
    request('/auth/login/', { method: 'POST', body: { username, password }, auth: false }),
  logout: () => request('/auth/logout/', { method: 'POST' }),
  me: () => request('/me/'),
  updateMe: (data) => request('/me/', { method: 'PATCH', body: data }),
  changePassword: (oldPassword, newPassword) =>
    request('/auth/change-password/', {
      method: 'POST',
      body: { old_password: oldPassword, new_password: newPassword },
    }),
  dashboard: () => request('/dashboard/'),

  users: (params = '') => request(`/users/${params}`),
  createUser: (data) => request('/users/', { method: 'POST', body: data }),
  updateUser: (id, data) => request(`/users/${id}/`, { method: 'PATCH', body: data }),
  deleteUser: (id) => request(`/users/${id}/`, { method: 'DELETE' }),

  notifications: (params = '') => request(`/notifications/${params}`),
  readNotification: (id) =>
    request(`/notifications/${id}/read/`, { method: 'POST' }),
  readAllNotifications: () =>
    request('/notifications/read-all/', { method: 'POST' }),
  deleteNotification: (id) =>
    request(`/notifications/${id}/`, { method: 'DELETE' }),

  courses: (params = '') => request(`/courses/${params}`),
  course: (id) => request(`/courses/${id}/`),
  createCourse: (data) => request('/courses/', { method: 'POST', body: data }),
  updateCourse: (id, data) => request(`/courses/${id}/`, { method: 'PATCH', body: data }),
  deleteCourse: (id) => request(`/courses/${id}/`, { method: 'DELETE' }),
  lecturers: () => request('/users/?role=dosen'),
  joinCourse: (code) => request('/courses/join/', { method: 'POST', body: { code } }),
  leaveCourse: (id) => request(`/courses/${id}/leave/`, { method: 'POST' }),
  participants: (id) => request(`/courses/${id}/participants/`),
  addParticipant: (id, data) =>
    request(`/courses/${id}/participants/`, { method: 'POST', body: data }),
  removeParticipant: (id, memberId) =>
    request(`/courses/${id}/participants/${memberId}/`, { method: 'DELETE' }),
  regenerateCode: (id) =>
    request(`/courses/${id}/regenerate-code/`, { method: 'POST' }),

  addContent: (courseId, formData) =>
    request(`/courses/${courseId}/contents/`, { method: 'POST', body: formData }),
  updateContent: (id, formData) =>
    request(`/contents/${id}/`, { method: 'PATCH', body: formData }),
  deleteContent: (id) => request(`/contents/${id}/`, { method: 'DELETE' }),
  comments: (contentId) => request(`/contents/${contentId}/comments/`),
  addComment: (contentId, comment) =>
    request(`/contents/${contentId}/comments/`, { method: 'POST', body: { comment } }),
  updateComment: (id, comment) =>
    request(`/comments/${id}/`, { method: 'PATCH', body: { comment } }),
  deleteComment: (id) => request(`/comments/${id}/`, { method: 'DELETE' }),

  addAnnouncement: (courseId, data) =>
    request(`/courses/${courseId}/announcements/`, { method: 'POST', body: data }),
  updateAnnouncement: (id, data) =>
    request(`/announcements/${id}/`, { method: 'PATCH', body: data }),
  deleteAnnouncement: (id) => request(`/announcements/${id}/`, { method: 'DELETE' }),

  addAssignment: (courseId, data) =>
    request(`/courses/${courseId}/assignments/`, { method: 'POST', body: data }),
  updateAssignment: (id, data) =>
    request(`/assignments/${id}/`, { method: 'PATCH', body: data }),
  deleteAssignment: (id) => request(`/assignments/${id}/`, { method: 'DELETE' }),
  assignment: (id) => request(`/assignments/${id}/`),
  submitAssignment: (id, formData) =>
    request(`/assignments/${id}/submit/`, { method: 'POST', body: formData }),
  gradeSubmission: (id, data) =>
    request(`/submissions/${id}/grade/`, { method: 'POST', body: data }),

  addQuiz: (courseId, data) =>
    request(`/courses/${courseId}/quizzes/`, { method: 'POST', body: data }),
  updateQuiz: (id, data) => request(`/quizzes/${id}/`, { method: 'PATCH', body: data }),
  deleteQuiz: (id) => request(`/quizzes/${id}/`, { method: 'DELETE' }),
  quiz: (id) => request(`/quizzes/${id}/`),
  startQuiz: (id) => request(`/quizzes/${id}/start/`, { method: 'POST' }),
  submitQuiz: (id, answers) =>
    request(`/quizzes/${id}/submit/`, { method: 'POST', body: { answers } }),
  addQuestion: (quizId, data) =>
    request(`/quizzes/${quizId}/questions/`, { method: 'POST', body: data }),
  updateQuestion: (id, data) =>
    request(`/questions/${id}/`, { method: 'PATCH', body: data }),
  deleteQuestion: (id) => request(`/questions/${id}/`, { method: 'DELETE' }),

  forum: (id) => request(`/forum/${id}/`),
  createTopic: (courseId, data) =>
    request(`/courses/${courseId}/forum/`, { method: 'POST', body: data }),
  updateTopic: (id, data) => request(`/forum/${id}/`, { method: 'PATCH', body: data }),
  deleteTopic: (id) => request(`/forum/${id}/`, { method: 'DELETE' }),
  replyTopic: (topicId, body) =>
    request(`/forum/${topicId}/`, { method: 'POST', body: { body } }),
  updateReply: (id, body) =>
    request(`/forum-posts/${id}/`, { method: 'PATCH', body: { body } }),
  deleteReply: (id) => request(`/forum-posts/${id}/`, { method: 'DELETE' }),

  grades: (courseId) => request(`/courses/${courseId}/grades/`),
  gradesExportUrl: (courseId) => `${BASE_URL}/courses/${courseId}/grades/export/`,

  attendance: (courseId) => request(`/courses/${courseId}/attendance/`),
  addAttendanceSession: (courseId, data) =>
    request(`/courses/${courseId}/attendance/`, { method: 'POST', body: data }),
  attendanceDetail: (id) => request(`/attendance/${id}/`),
  updateAttendanceSession: (id, data) =>
    request(`/attendance/${id}/`, { method: 'PATCH', body: data }),
  deleteAttendanceSession: (id) =>
    request(`/attendance/${id}/`, { method: 'DELETE' }),
  saveAttendanceRecords: (id, records) =>
    request(`/attendance/${id}/records/`, { method: 'POST', body: { records } }),
  checkInAttendance: (id, data) =>
    request(`/attendance/${id}/check-in/`, { method: 'POST', body: data }),
}
