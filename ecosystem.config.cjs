module.exports = {
  apps: [
    {
      name: "comp1048-mock-exam",
      script: "server.py",
      interpreter: "python3",
      cwd: __dirname,
      env: {
        HOST: "0.0.0.0",
        PORT: "23333",
      },
      autorestart: true,
      max_restarts: 10,
      restart_delay: 2000,
    },
  ],
};
