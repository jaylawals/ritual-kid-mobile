function showLogin() {
    document.getElementById('loginModal').style.display = 'flex';
}

function hideLogin() {
    document.getElementById('loginModal').style.display = 'none';
}

function showRegister() {
    document.getElementById('registerModal').style.display = 'flex';
}

function hideRegister() {
    document.getElementById('registerModal').style.display = 'none';
}

function showToast(message, duration = 3000) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

document.getElementById('loginForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;

    try {
        const response = await fetch('/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (data.success) {
            showToast('Login successful! Redirecting...');
            setTimeout(() => {
                window.location.href = '/games';
            }, 1500);
        } else {
            showToast('Error: ' + data.message);
        }
    } catch (error) {
        showToast('Login failed. Please try again.');
        console.error('Error:', error);
    }
});

document.getElementById('registerForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const username = document.getElementById('registerUsername').value;
    const password = document.getElementById('registerPassword').value;

    if (password.length < 6) {
        showToast('Password must be at least 6 characters long');
        return;
    }

    try {
        const response = await fetch('/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (data.success) {
            showToast('Account created! Welcome to Ritual Kids! 🎉');
            setTimeout(() => {
                window.location.href = '/games';
            }, 1500);
        } else {
            showToast('Error: ' + data.message);
        }
    } catch (error) {
        showToast('Registration failed. Please try again.');
        console.error('Error:', error);
    }
});

async function updateBalance() {
    try {
        const response = await fetch('/api/get_balance');
        const data = await response.json();

        const balanceElement = document.getElementById('userBalance');
        if (balanceElement) {
            balanceElement.textContent = data.balance;
        }

        const gamesPlayedElement = document.getElementById('gamesPlayed');
        if (gamesPlayedElement) {
            gamesPlayedElement.textContent = data.games_played;
        }
    } catch (error) {
        console.error('Error fetching balance:', error);
    }
}

async function awardCoins(amount, game) {
    try {
        const response = await fetch('/api/award_coins', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ amount, game })
        });

        const data = await response.json();

        if (data.success) {
            showToast(`🎉 You earned ${data.coins_earned} Ritual Coins!`);
            updateBalance();
            celebrateWin(amount);
        } else {
            showToast('Error awarding coins: ' + data.message);
        }
    } catch (error) {
        console.error('Error awarding coins:', error);
    }
}

function celebrateWin(coins) {
    const celebration = document.createElement('div');
    celebration.style.cssText = `
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        font-size: 4rem;
        color: var(--ritual-green);
        z-index: 9999;
        animation: celebrate 1.5s ease-out;
        pointer-events: none;
    `;
    celebration.textContent = `+${coins} 🪙`;
    document.body.appendChild(celebration);

    const style = document.createElement('style');
    style.textContent = `
        @keyframes celebrate {
            0% {
                transform: translate(-50%, -50%) scale(0);
                opacity: 0;
            }
            50% {
                transform: translate(-50%, -50%) scale(1.2);
                opacity: 1;
            }
            100% {
                transform: translate(-50%, -100%) scale(1);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(style);

    setTimeout(() => {
        celebration.remove();
        style.remove();
    }, 1500);
}

document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

if (document.getElementById('userBalance')) {
    updateBalance();
    setInterval(updateBalance, 30000);
}

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        hideLogin();
        hideRegister();
    }
});

document.getElementById('loginModal')?.addEventListener('click', (e) => {
    if (e.target.id === 'loginModal') {
        hideLogin();
    }
});

document.getElementById('registerModal')?.addEventListener('click', (e) => {
    if (e.target.id === 'registerModal') {
        hideRegister();
    }
});