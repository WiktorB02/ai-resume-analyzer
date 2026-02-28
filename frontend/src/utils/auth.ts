const TOKEN_KEY = 'token'
const USER_KEY = 'user'
const REMEMBER_KEY = 'remember_me'

const getStorage = (): Storage => {
  const remember = localStorage.getItem(REMEMBER_KEY) === 'true'
  return remember ? localStorage : sessionStorage
}

export const getToken = (): string | null => {
  return localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY)
}

export const setToken = (token: string, rememberMe = false): void => {
  clearAuth()
  if (rememberMe) {
    localStorage.setItem(REMEMBER_KEY, 'true')
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    sessionStorage.setItem(TOKEN_KEY, token)
  }
}

export const removeToken = (): void => {
  localStorage.removeItem(TOKEN_KEY)
  sessionStorage.removeItem(TOKEN_KEY)
}

export const getUser = (): any | null => {
  const raw = localStorage.getItem(USER_KEY) || sessionStorage.getItem(USER_KEY)
  return raw ? JSON.parse(raw) : null
}

export const setUser = (user: any): void => {
  const storage = getStorage()
  storage.setItem(USER_KEY, JSON.stringify(user))
}

export const removeUser = (): void => {
  localStorage.removeItem(USER_KEY)
  sessionStorage.removeItem(USER_KEY)
}

export const clearAuth = (): void => {
  removeToken()
  removeUser()
  localStorage.removeItem(REMEMBER_KEY)
}
