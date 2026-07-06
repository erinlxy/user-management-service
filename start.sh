#!/usr/bin/env bash
# 用户管理服务 - 一键启动脚本（Linux）

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="venv"
PYTHON="${PYTHON:-python3}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-7981}"
LOG_FILE="${LOG_FILE:-server.log}"
PID_FILE="${PID_FILE:-server.pid}"

usage() {
    cat <<EOF
用法: ./start.sh [选项]

选项:
  -d, --daemon    后台运行
  -h, --help      显示帮助
  --stop          停止后台运行的服务

环境变量:
  PYTHON          Python 解释器，默认 python3
  HOST            监听地址，默认 0.0.0.0
  PORT            监听端口，默认 7981
  LOG_FILE        后台运行日志文件，默认 server.log
  PID_FILE        后台运行 PID 文件，默认 server.pid

示例:
  ./start.sh              # 前台启动
  ./start.sh -d           # 后台启动
  ./start.sh --stop       # 停止后台服务
EOF
}

check_python() {
    if ! command -v "$PYTHON" >/dev/null 2>&1; then
        echo "错误: 未找到 $PYTHON，请先安装 Python 3.8+" >&2
        exit 1
    fi

    if ! "$PYTHON" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)"; then
        echo "错误: 需要 Python 3.8 及以上版本" >&2
        exit 1
    fi
}

setup_venv() {
    if [ ! -d "$VENV_DIR" ]; then
        echo ">>> 创建虚拟环境..."
        "$PYTHON" -m venv "$VENV_DIR"
    fi

    # shellcheck disable=SC1091
    source "$VENV_DIR/bin/activate"

    echo ">>> 安装/更新依赖..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
}

is_running() {
    [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null
}

start_foreground() {
    setup_venv
    export HOST PORT
    echo ">>> 启动服务: http://${HOST}:${PORT}"
    echo ">>> 按 Ctrl+C 停止"
    exec python app.py
}

start_daemon() {
    if is_running; then
        echo "服务已在运行 (PID: $(cat "$PID_FILE"))"
        exit 0
    fi

    setup_venv
    export HOST PORT
    echo ">>> 后台启动服务: http://${HOST}:${PORT}"
    nohup python app.py >"$LOG_FILE" 2>&1 &
    echo $! >"$PID_FILE"
    echo ">>> 已启动 (PID: $(cat "$PID_FILE"))，日志: $LOG_FILE"
}

stop_daemon() {
    if ! is_running; then
        echo "服务未在运行"
        rm -f "$PID_FILE"
        exit 0
    fi

    PID="$(cat "$PID_FILE")"
    echo ">>> 停止服务 (PID: $PID)..."
    kill "$PID"
    rm -f "$PID_FILE"
    echo ">>> 服务已停止"
}

DAEMON=false
STOP=false

while [ $# -gt 0 ]; do
    case "$1" in
        -d | --daemon)
            DAEMON=true
            ;;
        --stop)
            STOP=true
            ;;
        -h | --help)
            usage
            exit 0
            ;;
        *)
            echo "未知选项: $1" >&2
            usage
            exit 1
            ;;
    esac
    shift
done

check_python

if [ "$STOP" = true ]; then
    stop_daemon
elif [ "$DAEMON" = true ]; then
    start_daemon
else
    start_foreground
fi
