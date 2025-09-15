document.getElementById('contact-form').addEventListener('submit', function(event) {
    event.preventDefault();
    alert('Thank you for your message! We will get back to you shortly.');
    this.reset();
});
document.querySelector("body")
document.getElementById('loginForm').addEventListener('submit', function(event) {
    event.preventDefault(); // Останавливаем стандартную отправку формы

    // Хардкод для правильного логина и пароля
    const correctEmail = "example@example.com";
    const correctPassword = "password123";

    // Получаем введенные пользователем данные
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    // Проверяем правильность логина и пароля
    if (username === correctEmail && password === correctPassword) {
        // Если правильные данные, перенаправляем на index.html
        window.location.href = 'index.html';
    } else {
        // Если неправильные данные, показываем сообщение об ошибке
        document.getElementById('errorMessage').style.display = 'block';
    }
});
