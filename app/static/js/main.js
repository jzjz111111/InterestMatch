// static/js/main.js

document.addEventListener('DOMContentLoaded', function() {
    // 初始化所有轮播图
    var carousels = document.querySelectorAll('.carousel[data-bs-ride="carousel"]');
    carousels.forEach(function(element) {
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
});