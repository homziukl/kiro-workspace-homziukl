---
inclusion: manual
description: "PM2 zarządzanie procesami: ecosystem.config, cluster mode"
---

# PM2 — zarządzanie procesami i serwisami

## Workflow

### Generowanie konfiguracji PM2
1. Przeanalizuj projekt: zidentyfikuj serwisy do uruchomienia
2. Wygeneruj `ecosystem.config.js`:

```javascript
module.exports = {
  apps: [
    {
      name: 'api',
      script: './dist/main.js',
      instances: 'max',
      exec_mode: 'cluster',
      env: { NODE_ENV: 'production', PORT: 3000 },
      max_memory_restart: '500M',
      error_file: './logs/api-error.log',
      out_file: './logs/api-out.log',
    },
    {
      name: 'worker',
      script: './dist/worker.js',
      instances: 2,
      env: { NODE_ENV: 'production' },
    }
  ]
};
```

### Komendy PM2
- `pm2 start ecosystem.config.js` — uruchom wszystkie serwisy
- `pm2 status` — sprawdź status
- `pm2 logs` — podgląd logów
- `pm2 restart all` — restart
- `pm2 stop all` — zatrzymaj
- `pm2 delete all` — usuń z PM2
- `pm2 monit` — monitoring w terminalu
- `pm2 save` — zapisz konfigurację
- `pm2 startup` — auto-start po reboot

### Best Practices
- Cluster mode dla API (wykorzystaj wszystkie CPU cores)
- Fork mode dla workerów i cron jobów
- Max memory restart — automatyczny restart przy memory leak
- Log rotation: `pm2 install pm2-logrotate`
- Graceful shutdown: obsłuż SIGINT w aplikacji
