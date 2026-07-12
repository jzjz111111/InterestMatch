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
});