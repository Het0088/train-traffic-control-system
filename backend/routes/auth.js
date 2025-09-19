const express = require('express');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcryptjs');
const router = express.Router();

// Mock users
const users = [
  { id: '1', username: 'controller1', password: '$2a$10$hash', role: 'controller' },
  { id: '2', username: 'supervisor1', password: '$2a$10$hash', role: 'supervisor' }
];

router.post('/login', async (req, res) => {
  try {
    const { username, password, role } = req.body;
    
    // For demo, accept any credentials
    const user = {
      id: '1',
      username: username || 'demo_user',
      role: role || 'controller'
    };

    const token = jwt.sign(
      { userId: user.id, role: user.role },
      process.env.JWT_SECRET || 'demo-secret',
      { expiresIn: '24h' }
    );

    res.json({
      user: { id: user.id, username: user.username, role: user.role },
      token,
      message: 'Login successful'
    });
  } catch (error) {
    res.status(500).json({ error: 'Login failed' });
  }
});

router.post('/logout', (req, res) => {
  res.json({ message: 'Logout successful' });
});

module.exports = router;