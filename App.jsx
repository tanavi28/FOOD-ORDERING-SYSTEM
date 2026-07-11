import React, { useEffect, useState } from 'react';
import CustomerView from './views/CustomerView';
import AdminView from './views/AdminView';
import AuthPage from './AuthPage';
import { ChefHat, LogOut } from 'lucide-react';

export default function App() {
  const [authUser, setAuthUser] = useState(null);
  const [cart, setCart] = useState([]);

  useEffect(() => {
    try {
      const saved = localStorage.getItem('gourmetCurrentUser');
      if (saved) {
        setAuthUser(JSON.parse(saved));
      }
    } catch {
      localStorage.removeItem('gourmetCurrentUser');
    }
  }, []);

  const handleLogin = (user) => {
    setAuthUser(user);
    localStorage.setItem('gourmetCurrentUser', JSON.stringify(user));
  };

  const handleSignup = (user) => {
    setAuthUser(user);
    localStorage.setItem('gourmetCurrentUser', JSON.stringify(user));
  };

  const handleLogout = () => {
    setAuthUser(null);
    localStorage.removeItem('gourmetCurrentUser');
    setCart([]);
  };

  const addToCart = (item) => {
    setCart((prevCart) => {
      const idx = prevCart.findIndex((cartItem) => cartItem.id === item.id);
      if (idx > -1) {
        const next = [...prevCart];
        next[idx] = { ...next[idx], qty: next[idx].qty + 1 };
        return next;
      }
      return [...prevCart, { id: item.id, name: item.name, price: item.price, qty: 1 }];
    });
  };

  const updateCartQuantity = (itemId, change) => {
    setCart((prevCart) =>
      prevCart
        .map((item) => {
          if (item.id === itemId) {
            const nextQty = item.qty + change;
            return nextQty <= 0 ? null : { ...item, qty: nextQty };
          }
          return item;
        })
        .filter(Boolean)
    );
  };

  const clearCart = () => setCart([]);

  if (!authUser) {
    return (
      <div className="app-container">
        <main className="main-content" style={{ padding: '3rem 2rem' }}>
          <AuthPage onLogin={handleLogin} onSignup={handleSignup} />
        </main>
      </div>
    );
  }

  const isAdmin = authUser.role === 'admin';

  return (
    <div className="app-container">
      <header className="navbar">
        <div className="brand-section">
          <div className="logo-icon">
            <ChefHat size={32} />
          </div>
          <div>
            <h1 className="logo-text">GourmetAI Eats</h1>
            <p style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontWeight: '600', letterSpacing: '0.3px', margin: 0, textTransform: 'uppercase' }}>
              {isAdmin ? 'Owner Dashboard' : 'Customer Ordering'}
            </p>
          </div>
        </div>

        <div className="nav-controls">
          <span className={`role-badge ${isAdmin ? 'admin' : 'customer'}`}>
            {isAdmin ? 'Admin Login' : 'Customer Login'}
          </span>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div style={{ textAlign: 'right' }}>
              <div style={{ fontSize: '0.85rem', fontWeight: 700 }}>{authUser.name}</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{authUser.email}</div>
            </div>
            <button className="role-switch-btn" onClick={handleLogout}>
              <LogOut size={16} /> Logout
            </button>
          </div>
        </div>
      </header>

      <main className="main-content">
        {isAdmin ? (
          <AdminView />
        ) : (
          <CustomerView cart={cart} addToCart={addToCart} updateCartQuantity={updateCartQuantity} clearCart={clearCart} />
        )}
      </main>

      <footer style={{ backgroundColor: 'var(--card-bg)', borderTop: '1px solid var(--border-color)', color: 'var(--text-muted)', padding: '1.5rem', textAlign: 'center', fontSize: '0.8rem', fontWeight: '500', transition: 'all var(--transition-normal)' }}>
        © {new Date().getFullYear()} GourmetAI Eats Restaurant. All rights reserved.
      </footer>
    </div>
  );
}
