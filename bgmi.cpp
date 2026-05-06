#include <SFML/Graphics.hpp>
#include <SFML/System.hpp>
#include <vector>
#include <cmath>
#include <iostream>

const int SCREEN_WIDTH = 800;
const int SCREEN_HEIGHT = 600;

class Entity {
public:
    sf::RectangleShape shape;
    float x, y, width, height, speed;
    int health;

    Entity(float x, float y, float width, float height, sf::Color color, float speed, int health)
        : x(x), y(y), width(width), height(height), speed(speed), health(health) {
        shape.setSize(sf::Vector2f(width, height));
        shape.setFillColor(color);
        shape.setPosition(x, y);
    }

    void updatePosition() {
        shape.setPosition(x, y);
    }

    bool collidesWith(const Entity& other) const {
        return shape.getGlobalBounds().intersects(other.shape.getGlobalBounds());
    }
};

class Player : public Entity {
public:
    Player(float x, float y) : Entity(x, y, 20, 20, sf::Color::Blue, 200, 100) {}

    void move(sf::Time deltaTime, const sf::RenderWindow& window) {
        if (sf::Keyboard::isKeyPressed(sf::Keyboard::W)) y -= speed * deltaTime.asSeconds();
        if (sf::Keyboard::isKeyPressed(sf::Keyboard::S)) y += speed * deltaTime.asSeconds();
        if (sf::Keyboard::isKeyPressed(sf::Keyboard::A)) x -= speed * deltaTime.asSeconds();
        if (sf::Keyboard::isKeyPressed(sf::Keyboard::D)) x += speed * deltaTime.asSeconds();

        // Keep in bounds
        x = std::max(0.f, std::min(static_cast<float>(SCREEN_WIDTH - width), x));
        y = std::max(0.f, std::min(static_cast<float>(SCREEN_HEIGHT - height), y));
        updatePosition();
    }

    void takeDamage(int damage) {
        health -= damage;
        if (health <= 0) respawn();
    }

    void respawn() {
        x = SCREEN_WIDTH / 2.f;
        y = SCREEN_HEIGHT / 2.f;
        health = 100;
        updatePosition();
    }
};

class Enemy : public Entity {
public:
    Enemy(float x, float y) : Entity(x, y, 20, 20, sf::Color::Red, 100, 50) {}

    void update(sf::Time deltaTime, const Player& player) {
        // Simple AI: chase player
        float dx = player.x - x;
        float dy = player.y - y;
        float distance = std::sqrt(dx * dx + dy * dy);
        if (distance > 0) {
            x += (dx / distance) * speed * deltaTime.asSeconds();
            y += (dy / distance) * speed * deltaTime.asSeconds();
        }
        updatePosition();
    }

    bool takeDamage(int damage) {
        health -= damage;
        return health <= 0;
    }
};

class Bullet : public Entity {
public:
    float vx, vy;

    Bullet(float x, float y, float targetX, float targetY)
        : Entity(x, y, 5, 5, sf::Color::Yellow, 500, 1) {
        float dx = targetX - x;
        float dy = targetY - y;
        float distance = std::sqrt(dx * dx + dy * dy);
        vx = (dx / distance) * speed;
        vy = (dy / distance) * speed;
    }

    void update(sf::Time deltaTime) {
        x += vx * deltaTime.asSeconds();
        y += vy * deltaTime.asSeconds();
        updatePosition();
    }

    bool isOffScreen() const {
        return x < 0 || x > SCREEN_WIDTH || y < 0 || y > SCREEN_HEIGHT;
    }
};

int main() {
    sf::RenderWindow window(sf::VideoMode(SCREEN_WIDTH, SCREEN_HEIGHT), "BGMI-Like 2D Battle Royale");
    window.setFramerateLimit(60);

    sf::Font font;
    if (!font.loadFromFile("arial.ttf")) { // Ensure a font file is available (e.g., download Arial)
        std::cerr << "Error loading font\n";
        return -1;
    }

    Player player(SCREEN_WIDTH / 2.f, SCREEN_HEIGHT / 2.f);
    std::vector<Enemy> enemies;
    std::vector<Bullet> bullets;
    int score = 0;

    // Spawn initial enemies
    for (int i = 0; i < 5; ++i) {
        enemies.emplace_back(rand() % (SCREEN_WIDTH - 20), rand() % (SCREEN_HEIGHT - 20));
    }

    sf::Clock clock;
    while (window.isOpen()) {
        sf::Time deltaTime = clock.restart();
        sf::Event event;
        while (window.pollEvent(event)) {
            if (event.type == sf::Event::Closed) window.close();
            if (event.type == sf::Event::MouseButtonPressed && event.mouseButton.button == sf::Mouse::Left) {
                sf::Vector2i mousePos = sf::Mouse::getPosition(window);
                bullets.emplace_back(player.x + 10, player.y + 10, mousePos.x, mousePos.y);
            }
        }

        player.move(deltaTime, window);

        // Update enemies
        for (auto& enemy : enemies) {
            enemy.update(deltaTime, player);
            if (enemy.collidesWith(player)) {
                player.takeDamage(10);
            }
        }

        // Update bullets
        bullets.erase(std::remove_if(bullets.begin(), bullets.end(),
            [](const Bullet& b) { return b.isOffScreen(); }), bullets.end());

        for (auto it = bullets.begin(); it != bullets.end(); ) {
            it->update(deltaTime);
            bool hit = false;
            for (auto eIt = enemies.begin(); eIt != enemies.end(); ) {
                if (it->collidesWith(*eIt)) {
                    if (eIt->takeDamage(25)) {
                        eIt = enemies.erase(eIt);
                        ++score;
                    } else {
                        ++eIt;
                    }
                    hit = true;
                    break;
                } else {
                    ++eIt;
                }
            }
            if (hit) {
                it = bullets.erase(it);
            } else {
                ++it;
            }
        }

        // Win condition
        if (enemies.empty()) {
            // Respawn enemies
            for (int i = 0; i < 5; ++i) {
                enemies.emplace_back(rand() % (SCREEN_WIDTH - 20), rand() % (SCREEN_HEIGHT - 20));
            }
            std::cout << "You Win! All enemies eliminated. Respawning...\n";
        }

        // Draw
        window.clear(sf::Color::Green); // Background
        window.draw(player.shape);
        for (const auto& enemy : enemies) window.draw(enemy.shape);
        for (const auto& bullet : bullets) window.draw(bullet.shape);

        // UI
        sf::Text healthText("Health: " + std::to_string(player.health), font, 24);
        healthText.setPosition(10, 10);
        healthText.setFillColor(sf::Color::White);
        window.draw(healthText);

        sf::Text scoreText("Score: " + std::to_string(score), font, 24);
        scoreText.setPosition(10, 40);
        scoreText.setFillColor(sf::Color::White);
        window.draw(scoreText);

        window.display();
    }

    return 0;
}

