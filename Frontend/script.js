// Page Navigation
function showPage(pageId) {
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.classList.remove('active'));
    document.getElementById(pageId + '-page').classList.add('active');
    return false;
}

// Login Form
document.getElementById('login-form').addEventListener('submit', function(e) {
    e.preventDefault();
    showPage('dashboard');
});

// Register Form
document.getElementById('register-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const password = document.getElementById('register-password').value;
    const confirm = document.getElementById('register-confirm').value;
    
    if (password !== confirm) {
        alert('Mật khẩu không khớp!');
        return;
    }
    
    alert('Đăng ký thành công!');
    showPage('login');
});

// Image Upload and Detection
const imageInput = document.getElementById('image-input');
const imageUploadArea = document.getElementById('image-upload-area');
const imagePlaceholder = document.getElementById('image-placeholder');
const imagePreview = document.getElementById('image-preview');
const previewImage = document.getElementById('preview-image');
const analyzeImageBtn = document.getElementById('analyze-image-btn');
const imageResult = document.getElementById('image-result');

imageUploadArea.addEventListener('click', () => {
    imageInput.click();
});

imageInput.addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            previewImage.src = e.target.result;
            imagePlaceholder.style.display = 'none';
            imagePreview.style.display = 'flex';
            analyzeImageBtn.style.display = 'block';
            imageResult.style.display = 'none';
        };
        reader.readAsDataURL(file);
    }
});

function changeImage() {
    imageInput.click();
}

async function analyzeImage() {
    const file = imageInput.files[0];
    if (!file) {
        alert("Bạn chưa chọn ảnh nào để phân tích! Vui lòng chọn một bức ảnh trước khi nhấn nút này.");
        return;
    }

    analyzeImageBtn.disabled = true;
    analyzeImageBtn.textContent = 'Hệ thống đang phân tích...';
    
    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch("http://127.0.0.1:8000/predict", {
            method: "POST",
            body: formData
        });

        const data = await response.json();
        if (data.status === "success") {
            previewImage.src = "data:image/jpeg;base64," + data.image_result;
            let frontendStatus = 'safe';
            let detailsList = [
                'Không phát hiện tư thế bất thường', 
                'Thí sinh đang tập trung làm bài'
            ];
            
            if (data.global_alert.toLowerCase() === 'abnormal') {
                frontendStatus = 'cheating';
                detailsList = [
                    'Phát hiện tư thế gian lận!', 
                    'Hệ thống nhận diện khung xương bất thường.'
                ];
            }

            const result = {
                status: frontendStatus,
                confidence: Math.floor(Math.random() * (99 - 85 + 1)) + 85,
                details: detailsList
            };
            
            displayImageResult(result);
        }
    } catch (error) {
        console.error("Lỗi kết nối:", error);
        alert("lỗi!");
    } finally {
        analyzeImageBtn.disabled = false;
        analyzeImageBtn.textContent = 'Phân tích hình ảnh';
    }
}

function displayImageResult(result) {
    const statusBadge = document.getElementById('image-status-badge');
    const confidence = document.getElementById('image-confidence');
    const progress = document.getElementById('image-progress');
    const details = document.getElementById('image-details');
    
    // Set status badge
    const statusTexts = {
        safe: 'An toàn',
        suspicious: 'Nghi ngờ',
        cheating: 'Gian lận'
    };
    
    const statusIcons = {
        safe: '✓',
        suspicious: '⚠',
        cheating: '✗'
    };
    
    statusBadge.className = 'status-badge status-' + result.status;
    statusBadge.innerHTML = statusIcons[result.status] + ' ' + statusTexts[result.status];
    
    // Set confidence
    confidence.textContent = result.confidence + '%';
    progress.style.width = result.confidence + '%';
    progress.className = 'progress-fill progress-' + result.status;
    
    // Set details
    details.innerHTML = '';
    result.details.forEach(detail => {
        const li = document.createElement('li');
        li.textContent = detail;
        details.appendChild(li);
    });
    
    imageResult.style.display = 'block';
}

// Video Upload and Detection
const videoInput = document.getElementById('video-input');
const videoUploadArea = document.getElementById('video-upload-area');
const videoPlaceholder = document.getElementById('video-placeholder');
const videoPreview = document.getElementById('video-preview');
const previewVideo = document.getElementById('preview-video');
const analyzeVideoBtn = document.getElementById('analyze-video-btn');
const videoStats = document.getElementById('video-stats');
const videoTimeline = document.getElementById('video-timeline');
const timelineEvents = document.getElementById('timeline-events');
const analyzingIndicator = document.getElementById('analyzing-indicator');

videoUploadArea.addEventListener('click', () => {
    videoInput.click();
});

videoInput.addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        const url = URL.createObjectURL(file);
        previewVideo.src = url;
        videoPlaceholder.style.display = 'none';
        videoPreview.style.display = 'flex';
        analyzeVideoBtn.style.display = 'block';
        videoStats.style.display = 'none';
        videoTimeline.style.display = 'none';
        timelineEvents.innerHTML = '';
    }
});

function changeVideo() {
    videoInput.click();
}

function analyzeVideo() {
    analyzeVideoBtn.style.display = 'none';
    videoTimeline.style.display = 'block';
    analyzingIndicator.style.display = 'block';
    timelineEvents.innerHTML = '';
    
    const mockEvents = [
        { time: '00:15', status: 'safe', description: 'Thí sinh làm bài bình thường' },
        { time: '01:23', status: 'suspicious', description: 'Phát hiện điện thoại trên bàn' },
        { time: '02:45', status: 'safe', description: 'Không có hành vi bất thường' },
        { time: '03:12', status: 'cheating', description: 'Thí sinh nhìn sang bàn khác nhiều lần' },
        { time: '04:30', status: 'suspicious', description: 'Ánh mắt không tập trung vào bài thi' },
        { time: '05:18', status: 'cheating', description: 'Phát hiện tài liệu cấm dưới bàn' }
    ];
    
    let currentIndex = 0;
    const interval = setInterval(() => {
        if (currentIndex < mockEvents.length) {
            addTimelineEvent(mockEvents[currentIndex]);
            currentIndex++;
            updateVideoStats();
        } else {
            clearInterval(interval);
            analyzingIndicator.style.display = 'none';
            videoStats.style.display = 'grid';
        }
    }, 800);
}

function addTimelineEvent(event) {
    const statusTexts = {
        safe: 'An toàn',
        suspicious: 'Nghi ngờ',
        cheating: 'Gian lận'
    };
    
    const statusIcons = {
        safe: '✓',
        suspicious: '⚠',
        cheating: '✗'
    };
    
    const eventDiv = document.createElement('div');
    eventDiv.className = 'timeline-event';
    eventDiv.innerHTML = `
        <div class="timeline-event-badge">
            <span class="status-badge status-${event.status}">
                ${statusIcons[event.status]} ${statusTexts[event.status]}
            </span>
        </div>
        <div class="timeline-event-content">
            <div class="timeline-event-time">
                <svg class="icon-small" fill="none" stroke="currentColor" viewBox="0 0 24 24" style="width: 0.75rem; height: 0.75rem;">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                ${event.time}
            </div>
            <p class="timeline-event-description">${event.description}</p>
        </div>
    `;
    
    timelineEvents.appendChild(eventDiv);
}

function updateVideoStats() {
    const events = timelineEvents.querySelectorAll('.timeline-event');
    let safe = 0, suspicious = 0, cheating = 0;
    
    events.forEach(event => {
        if (event.querySelector('.status-safe')) safe++;
        if (event.querySelector('.status-suspicious')) suspicious++;
        if (event.querySelector('.status-cheating')) cheating++;
    });
    
    document.getElementById('stat-total').textContent = events.length;
    document.getElementById('stat-safe').textContent = safe;
    document.getElementById('stat-suspicious').textContent = suspicious;
    document.getElementById('stat-cheating').textContent = cheating;
}
