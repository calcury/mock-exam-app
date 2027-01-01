#!/usr/bin/env bash
# ==============================================================================
# COMP1048 Mock Exam App - 自动化拉取 GitHub 更新与重启服务脚本
# 参照 clawbot-agent/scripts/update-and-restart.sh
# ==============================================================================

set -euo pipefail

umask 0002

APP_DIR="/home/calcury/app/comp1048-mock-exam"
SERVICE_USER="calcury"
SERVICE_NAME="comp1048-mock-exam"
PORT="${PORT:-23333}"

if [ "$(id -un)" != "${SERVICE_USER}" ]; then
    SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
    echo "========================================================"
    echo "⚙️ 切换为 ${SERVICE_USER} 身份执行部署..."
    echo "========================================================"
    if [ "$(id -u)" -eq 0 ] && command -v runuser >/dev/null 2>&1; then
        exec runuser -u "${SERVICE_USER}" -- env HOME="/home/${SERVICE_USER}" bash "${SCRIPT_PATH}" "$@"
    elif command -v sudo >/dev/null 2>&1; then
        exec sudo -H -u "${SERVICE_USER}" -- bash "${SCRIPT_PATH}" "$@"
    else
        echo "❌ 无法切换到 ${SERVICE_USER}。请以该用户运行，或配置 sudo 后重试。" >&2
        exit 1
    fi
fi

CURRENT_USER="$(whoami)"
echo "========================================================"
echo "🚀 开始更新与重启 Mock Exam App 服务"
echo "👤 执行账号: ${CURRENT_USER} (UID: $(id -u))"
echo "📅 执行时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "========================================================"

export PATH="/home/calcury/nodejs/bin:/usr/local/bin:/usr/bin:/bin:${PATH:-}"
export PM2_HOME="/home/calcury/.pm2"
export GIT_TERMINAL_PROMPT=0

if [ ! -w "${APP_DIR}" ] || { [ -e "${PM2_HOME}" ] && [ ! -w "${PM2_HOME}" ]; }; then
    echo "❌ 权限检查失败: ${CURRENT_USER} 无法写入应用目录或 PM2 目录。" >&2
    exit 1
fi

cd "${APP_DIR}"
git config --global --add safe.directory "${APP_DIR}" 2>/dev/null || true

echo ""
echo "📥 [1/3] 正在拉取 GitHub origin/main 最新代码..."
FETCH_OK=0
for i in 1 2 3; do
    if git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=15 fetch origin main; then
        FETCH_OK=1
        break
    else
        echo "⚠️ 访问 GitHub 超时或失败，第 $i/3 次重试..."
        sleep 2
    fi
done

if [ "$FETCH_OK" -eq 1 ]; then
    git checkout main
    git merge --ff-only origin/main || git pull origin main --ff-only
    LATEST_COMMIT="$(git log -1 --format='%h - %s (%cr) <%an>')"
    echo "✅ 已同步至最新提交: ${LATEST_COMMIT}"
else
    echo "⚠️ 无法连接至 GitHub，将使用本地代码继续重启流程。"
fi

echo ""
echo "🔄 [2/3] 重启后台服务 (${SERVICE_NAME})..."
pm2 startOrRestart ecosystem.config.cjs --only "${SERVICE_NAME}"
pm2 save >/dev/null 2>&1 || true

echo ""
echo "🩺 [3/3] 健康检查..."
sleep 2
curl -fsS "http://127.0.0.1:${PORT}/api/health" && echo "" || echo "⚠️ 健康检查暂未响应，请查看 PM2 日志。"

echo ""
echo "========================================================"
echo "🎉 部署完成！当前 PM2 服务状态:"
echo "========================================================"
pm2 status "${SERVICE_NAME}"

echo ""
echo "📋 最新运行日志预览:"
echo "--------------------------------------------------------"
pm2 logs "${SERVICE_NAME}" --lines 12 --nostream
echo "--------------------------------------------------------"
echo "✅ Mock Exam App 更新并启动成功！"
