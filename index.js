const mineflayer = require('mineflayer');

const botArgs = {
    host: 'zerokira.aternos.me', // Replace with your server IP
    port: 60574,                      // Default port for Java
    username: 'live67',               // Bot's in-game name
    version: '1.21.4'                  // Change to your server version
};

function initBot() {
    const bot = mineflayer.createBot(botArgs);

    bot.on('spawn', () => {
        console.log('Bot has joined the server!');
        // Simple Anti-AFK: Jump every 30 seconds
        setInterval(() => {
            bot.setControlState('jump', true);
            setTimeout(() => bot.setControlState('jump', false), 500);
        }, 30000);
    });

    bot.on('chat', (username, message) => {
        if (username === bot.username) return;
        if (message === 'hello') bot.chat('I am keeping the server alive!');
    });

    bot.on('error', (err) => console.log('Error:', err));

    // Auto-reconnect if kicked
    bot.on('end', () => {
        console.log('Bot disconnected. Reconnecting in 10 seconds...');
        setTimeout(initBot, 10000);
    });
}

initBot();
