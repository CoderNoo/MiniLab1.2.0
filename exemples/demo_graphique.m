% Tracé de deux courbes
x = linspace(0, 2*pi, 200);

figure(1);
plot(x, sin(x), 'b-', 'LineWidth', 2);
hold on;
plot(x, cos(x), 'r--');
grid on;
title('Sinus et cosinus');
xlabel('x (rad)');
ylabel('amplitude');
legend('sin', 'cos');
