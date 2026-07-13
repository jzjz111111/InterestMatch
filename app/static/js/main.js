// static/js/main.js

document.addEventListener('DOMContentLoaded', function() {
    // 初始化所有轮播图
    var carousels = document.querySelectorAll('.carousel[data-bs-ride="carousel"]');
    carousels.forEach(function (element) {
        new bootstrap.Carousel(element, {
            interval: 3000,
            wrap: true,
            pause: 'hover'
        });
    });
    const bioInput = document.getElementById('bioInput');
    const hobbyTags = document.querySelectorAll('.hobby-tag');
    const clearBtn = document.getElementById('clearHobby');

    hobbyTags.forEach(tag => {
        // 点击事件
        tag.addEventListener('click', function () {
            const hobbyText = this.innerText.trim();
            // 拆分输入框内所有爱好
            let hobbyArr = bioInput.value.split(',')
                .map(item => item.trim())
                .filter(item => item);

            if (hobbyArr.includes(hobbyText)) {
                // 第二次点击：删除文本框内容 + 变回无填充边框样式
                hobbyArr = hobbyArr.filter(item => item !== hobbyText);
                this.classList.remove('btn-success');
                this.classList.add('btn-outline-success');
            } else {
                // 第一次点击：添加文本 + 填充绿色变色
                hobbyArr.push(hobbyText);
                this.classList.remove('btn-outline-success');
                this.classList.add('btn-success');
            }
            // 重新拼接回填输入框
            bioInput.value = hobbyArr.join(',');
        });

        // 页面加载时，根据已保存兴趣自动高亮标签
        const savedHobbies = bioInput.value.split(',')
            .map(item => item.trim())
            .filter(item => item);
        if (savedHobbies.includes(tag.innerText.trim())) {
            tag.classList.remove('btn-outline-success');
            tag.classList.add('btn-success');
        }
    });

    // 一键清空按钮
    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            bioInput.value = '';
            hobbyTags.forEach(tag => {
                tag.classList.remove('btn-success');
                tag.classList.add('btn-outline-success');
            })
        })
    }
// 资讯筛选逻辑
    const filterButtons = document.querySelectorAll('.filter-btn');
    const allTweetBlocks = document.querySelectorAll('.tweet-block');

    filterButtons.forEach(btn => {
        btn.addEventListener('click', function () {
            // 清除所有按钮激活样式
            filterButtons.forEach(b => b.classList.remove('active'));
            // 当前点击按钮加上绿色激活
            this.classList.add('active');
            const selectCate = this.dataset.cate;
            // 只展示选中分类，其余全部隐藏
            allTweetBlocks.forEach(block => {
                block.style.display = block.dataset.targetCate === selectCate ? 'block' : 'none';
            })
        })
    })
    // 页面加载默认自动激活第一个分类按钮
    if (filterButtons.length > 0) {
        filterButtons[0].classList.add('active');
        // 默认只显示第一个分类的资讯
        const firstCate = filterButtons[0].dataset.cate;
        allTweetBlocks.forEach(block => {
            block.style.display = block.dataset.targetCate === firstCate ? 'block' : 'none';
        })
    }

    // ========== 聊天功能 ==========
    const chatInputForm = document.getElementById('chatInputForm');
    const chatInput = document.getElementById('chatInput');
    const chatMessages = document.getElementById('chatMessages');
    let currentUserId = null;
    let pollingInterval = null;

    if (chatInputForm) {
        currentUserId = chatInputForm.dataset.userId;
        
        // 表单提交事件
        chatInputForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const content = chatInput.value.trim();
            
            if (!content) return;
            
            // 使用AJAX发送消息
            const formData = new FormData();
            formData.append('content', content);
            
            fetch(`/messages/send_ajax/${currentUserId}`, {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 清空输入框
                    chatInput.value = '';
                    
                    // 动态添加消息到聊天界面
                    addMessageToChat(data.message);
                    
                    // 刷新聊天记录
                    refreshChatRecords();
                } else {
                    alert(data.error || '发送失败');
                }
            })
            .catch(error => {
                console.error('发送消息失败:', error);
                alert('发送失败，请重试');
            });
        });
        
        // 启动定时轮询，每3秒刷新一次聊天记录
        startPolling();
    }

    // 添加消息到聊天界面
    function addMessageToChat(message) {
        // 移除空聊天提示
        const emptyChat = chatMessages.querySelector('.empty-chat');
        if (emptyChat) {
            emptyChat.remove();
        }
        
        // 检查是否需要添加日期分隔符
        const msgDate = message.send_time.substring(0, 10);
        const lastDateDivider = chatMessages.querySelector('.msg-date-divider:last-child');
        const lastDate = lastDateDivider ? lastDateDivider.querySelector('span').textContent : '';
        
        if (msgDate !== lastDate) {
            const dateDivider = document.createElement('div');
            dateDivider.className = 'msg-date-divider';
            dateDivider.innerHTML = `<span>${msgDate}</span>`;
            chatMessages.appendChild(dateDivider);
        }
        
        // 创建消息元素
        const msgWrapper = document.createElement('div');
        msgWrapper.className = `msg-wrapper ${message.is_self ? 'msg-self' : 'msg-other'}`;
        
        const msgBubble = document.createElement('div');
        msgBubble.className = `msg-bubble ${message.is_self ? 'msg-bubble-self' : 'msg-bubble-other'}`;
        msgBubble.textContent = message.content;
        
        const msgTime = document.createElement('div');
        msgTime.className = 'msg-time';
        msgTime.textContent = message.send_time.substring(11, 16);
        
        msgWrapper.appendChild(msgBubble);
        msgWrapper.appendChild(msgTime);
        chatMessages.appendChild(msgWrapper);
        
        // 滚动到底部
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // 刷新聊天记录
    function refreshChatRecords() {
        if (!currentUserId) return;
        
        fetch(`/messages/get_chat/${currentUserId}`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 清空当前聊天记录
                    chatMessages.innerHTML = '';
                    
                    if (data.chat_records.length === 0) {
                        chatMessages.innerHTML = '<div class="empty-chat"><p>暂无聊天记录，发送第一条消息吧</p></div>';
                        return;
                    }
                    
                    // 重新添加所有消息
                    let currentDate = '';
                    data.chat_records.forEach(msg => {
                        const msgDate = msg.send_time.substring(0, 10);
                        
                        if (msgDate !== currentDate) {
                            const dateDivider = document.createElement('div');
                            dateDivider.className = 'msg-date-divider';
                            dateDivider.innerHTML = `<span>${msgDate}</span>`;
                            chatMessages.appendChild(dateDivider);
                            currentDate = msgDate;
                        }
                        
                        addMessageToChat(msg);
                    });
                }
            })
            .catch(error => {
                console.error('刷新聊天记录失败:', error);
            });
    }

    // 启动定时轮询
    function startPolling() {
        if (pollingInterval) {
            clearInterval(pollingInterval);
        }
        
        pollingInterval = setInterval(() => {
            refreshChatRecords();
        }, 3000); // 每3秒刷新一次
    }

    // 页面卸载时清除轮询
    window.addEventListener('beforeunload', function() {
        if (pollingInterval) {
            clearInterval(pollingInterval);
        }
    });
});