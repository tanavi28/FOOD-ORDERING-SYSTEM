import PropTypes from 'prop-types';
import { useEffect, useState } from 'react';

const STORAGE_KEY = 'gourmetUsers';

const getStoredUsers = () => {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
  } catch {
    return [];
  }
};

const saveStoredUsers = (users) => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(users));
};

const validateEmail = (email) => {
  return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email);
};

export default function AuthPage({ onLogin, onSignup }) {
  const [mode, setMode] = useState('login');
  const [loginData, setLoginData] = useState({ email: '', password: '', role: 'customer' });
  const [signupData, setSignupData] = useState({ name: '', email: '', password: '', role: 'customer' });
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  useEffect(() => {
    const existing = getStoredUsers();
    if (existing.length === 0) {
      saveStoredUsers([
        {
          name: 'Restaurant Admin',
          email: 'admin@restaurant.com',
          password: 'admin123',
          role: 'admin'
        }
      ]);
    }
  }, []);

  const handleLoginSubmit = (event) => {
    event.preventDefault();
    setError('');
    setMessage('');

    const { email, password, role } = loginData;
    if (!email || !password) {
      setError('Please enter both email and password.');
      return;
    }

    const users = getStoredUsers();
    const foundUser = users.find(
      (user) => user.email.toLowerCase() === email.toLowerCase() && user.password === password && user.role === role
    );

    if (!foundUser) {
      setError('Login failed. Check email, password, and role selection.');
      return;
    }

    setMessage(`Welcome back, ${foundUser.name}!`);
    onLogin({ name: foundUser.name, email: foundUser.email, role: foundUser.role });
  };

  const handleSignupSubmit = (event) => {
    event.preventDefault();
    setError('');
    setMessage('');

    const { name, email, password, role } = signupData;

    if (!name.trim() || !email.trim() || !password.trim()) {
      setError('Please complete all signup fields.');
      return;
    }

    if (!validateEmail(email)) {
      setError('Please enter a valid email address.');
      return;
    }

    if (password.length < 6) {
      setError('Password should be at least 6 characters.');
      return;
    }

    const users = getStoredUsers();
    const duplicate = users.some((user) => user.email.toLowerCase() === email.toLowerCase());
    if (duplicate) {
      setError('An account with this email already exists.');
      return;
    }

    const newUser = {
      name: name.trim(),
      email: email.trim().toLowerCase(),
      password,
      role
    };

    saveStoredUsers([...users, newUser]);
    setMessage(`Account created successfully for ${newUser.role}. Signing you in now...`);
    onSignup({ name: newUser.name, email: newUser.email, role: newUser.role });
  };

  return (
    <div className="auth-shell">
      <div className="auth-card">
        <div className="auth-brand">
          <div>
            <h2>GourmetAI Eats</h2>
            <p>Sign in or sign up to continue as a Customer or Admin.</p>
          </div>
        </div>

        <div className="auth-tabs">
          <button
            type="button"
            className={`auth-tab ${mode === 'login' ? 'active' : ''}`}
            onClick={() => { setMode('login'); setError(''); setMessage(''); }}
          >
            Login
          </button>
          <button
            type="button"
            className={`auth-tab ${mode === 'signup' ? 'active' : ''}`}
            onClick={() => { setMode('signup'); setError(''); setMessage(''); }}
          >
            Sign Up
          </button>
        </div>

        {error && <div className="auth-error">{error}</div>}
        {message && <div className="auth-success">{message}</div>}

        {mode === 'login' ? (
          <form className="auth-form" onSubmit={handleLoginSubmit}>
            <div className="form-group">
              <label>Email</label>
              <input
                type="email"
                value={loginData.email}
                onChange={(e) => setLoginData({ ...loginData, email: e.target.value })}
                placeholder="you@example.com"
              />
            </div>
            <div className="form-group">
              <label>Password</label>
              <input
                type="password"
                value={loginData.password}
                onChange={(e) => setLoginData({ ...loginData, password: e.target.value })}
                placeholder="••••••••"
              />
            </div>
            <div className="form-group">
              <label>Sign in as</label>
              <select
                value={loginData.role}
                onChange={(e) => setLoginData({ ...loginData, role: e.target.value })}
              >
                <option value="customer">Customer</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <button type="submit" className="btn btn-primary btn-full">Log In</button>
          </form>
        ) : (
          <form className="auth-form" onSubmit={handleSignupSubmit}>
            <div className="form-group">
              <label>Full Name</label>
              <input
                type="text"
                value={signupData.name}
                onChange={(e) => setSignupData({ ...signupData, name: e.target.value })}
                placeholder="Jane Doe"
              />
            </div>
            <div className="form-group">
              <label>Email</label>
              <input
                type="email"
                value={signupData.email}
                onChange={(e) => setSignupData({ ...signupData, email: e.target.value })}
                placeholder="you@example.com"
              />
            </div>
            <div className="form-group">
              <label>Password</label>
              <input
                type="password"
                value={signupData.password}
                onChange={(e) => setSignupData({ ...signupData, password: e.target.value })}
                placeholder="Choose a strong password"
              />
            </div>
            <div className="form-group">
              <label>Account Type</label>
              <select
                value={signupData.role}
                onChange={(e) => setSignupData({ ...signupData, role: e.target.value })}
              >
                <option value="customer">Customer</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <button type="submit" className="btn btn-primary btn-full">Create Account</button>
            <p className="auth-note">
              Demo accounts are stored locally in your browser for this prototype.
            </p>
          </form>
        )}
      </div>
    </div>
  );
}

AuthPage.propTypes = {
  onLogin: PropTypes.func.isRequired,
  onSignup: PropTypes.func.isRequired,
};
