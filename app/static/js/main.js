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
});