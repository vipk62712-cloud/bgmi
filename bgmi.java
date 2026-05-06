import com.badlogic.gdx.Gdx;
import com.badlogic.gdx.Screen;
import com.badlogic.gdx.graphics.GL20;
import com.badlogic.gdx.graphics.OrthographicCamera;
import com.badlogic.gdx.graphics.g2d.SpriteBatch;
import com.badlogic.gdx.graphics.glutils.ShapeRenderer;
import com.badlogic.gdx.math.Rectangle;
import com.badlogic.gdx.math.Vector2;
import com.badlogic.gdx.utils.Array;
import com.badlogic.gdx.Input;

public class GameScreen implements Screen {
    private OrthographicCamera camera;
    private SpriteBatch batch;
    private ShapeRenderer shapeRenderer;
    private Player player;
    private Array<Enemy> enemies;
    private Array<Bullet> bullets;
    private int score = 0;

    @Override
    public void show() {
        camera = new OrthographicCamera();
        camera.setToOrtho(false, 800, 600);
        batch = new SpriteBatch();
        shapeRenderer = new ShapeRenderer();
        player = new Player(400, 300);
        enemies = new Array<>();
        bullets = new Array<>();
        // Spawn initial enemies
        for (int i = 0; i < 5; i++) {
            enemies.add(new Enemy((float) Math.random() * 780, (float) Math.random() * 580));
        }
    }

    @Override
    public void render(float delta) {
        Gdx.gl.glClearColor(0, 0.5f, 0, 1); // Green background
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT);

        // Handle input
        if (Gdx.input.isKeyPressed(Input.Keys.W)) player.y += player.speed;
        if (Gdx.input.isKeyPressed(Input.Keys.S)) player.y -= player.speed;
        if (Gdx.input.isKeyPressed(Input.Keys.A)) player.x -= player.speed;
        if (Gdx.input.isKeyPressed(Input.Keys.D)) player.x += player.speed;
        if (Gdx.input.isButtonPressed(Input.Buttons.LEFT)) {
            Vector2 mousePos = new Vector2(Gdx.input.getX(), Gdx.input.getY());
            camera.unproject(mousePos);
            bullets.add(new Bullet(player.x + 10, player.y + 10, mousePos.x, mousePos.y));
        }

        // Update player bounds
        player.x = Math.max(0, Math.min(800 - player.width, player.x));
        player.y = Math.max(0, Math.min(600 - player.height, player.y));

        // Update bullets
        for (int i = bullets.size - 1; i >= 0; i--) {
            Bullet bullet = bullets.get(i);
            bullet.update();
            if (bullet.isOffScreen()) {
                bullets.removeIndex(i);
            }
        }

        // Update enemies
        for (int i = enemies.size - 1; i >= 0; i--) {
            Enemy enemy = enemies.get(i);
            enemy.update(player);
            if (enemy.collidesWith(player)) {
                player.takeDamage(10);
            }
            // Check bullet collisions
            for (int j = bullets.size - 1; j >= 0; j--) {
                Bullet bullet = bullets.get(j);
                if (enemy.collidesWith(bullet)) {
                    if (enemy.takeDamage(25)) {
                        enemies.removeIndex(i);
                        score++;
                    }
                    bullets.removeIndex(j);
                    break;
                }
            }
        }

        // Win condition
        if (enemies.size == 0) {
            // Respawn enemies
            for (int i = 0; i < 5; i++) {
                enemies.add(new Enemy((float) Math.random() * 780, (float) Math.random() * 580));
            }
            Gdx.app.log("Game", "You Win! All enemies eliminated. Respawning...");
        }

        // Draw
        camera.update();
        batch.setProjectionMatrix(camera.combined);
        shapeRenderer.setProjectionMatrix(camera.combined);

        shapeRenderer.begin(ShapeRenderer.ShapeType.Filled);
        // Draw player (blue)
        shapeRenderer.setColor(0, 0, 1, 1);
        shapeRenderer.rect(player.x, player.y, player.width, player.height);
        // Draw enemies (red)
        shapeRenderer.setColor(1, 0, 0, 1);
        for (Enemy enemy : enemies) {
            shapeRenderer.rect(enemy.x, enemy.y, enemy.width, enemy.height);
        }
        // Draw bullets (yellow)
        shapeRenderer.setColor(1, 1, 0, 1);
        for (Bullet bullet : bullets) {
            shapeRenderer.rect(bullet.x, bullet.y, bullet.width, bullet.height);
        }
        shapeRenderer.end();

        // UI (simple text; for better UI, use Scene2D)
        batch.begin();
        // Note: Add font rendering here if needed (e.g., BitmapFont)
        batch.end();
    }

    @Override
    public void resize(int width, int height) {}

    @Override
    public void pause() {}

    @Override
    public void resume() {}

    @Override
    public void hide() {}

    @Override
    public void dispose() {
        batch.dispose();
        shapeRenderer.dispose();
    }
}

class Player {
    float x, y, width = 20, height = 20, speed = 200, health = 100, maxHealth = 100;

    void takeDamage(float damage) {
        health -= damage;
        if (health <= 0) respawn();
    }

    void respawn() {
        x = 400;
        y = 300;
        health = maxHealth;
    }
}

class Enemy {
    float x, y, width = 20, height = 20, speed = 100, health = 50;

    void update(Player player) {
        float dx = player.x - x;
        float dy = player.y - y;
        float distance = (float) Math.sqrt(dx * dx + dy * dy);
        if (distance > 0) {
            x += (dx / distance) * speed * Gdx.graphics.getDeltaTime();
            y += (dy / distance) * speed * Gdx.graphics.getDeltaTime();
        }
    }

    boolean collidesWith(Object other) {
        if (other instanceof Player) {
            Player p = (Player) other;
            return x < p.x + p.width && x + width > p.x && y < p.y + p.height && y + height > p.y;
        } else if (other instanceof Bullet) {
            Bullet b = (Bullet) other;
            return x < b.x + b.width && x + width > b.x && y < b.y + b.height && y + height > b.y;
        }
        return false;
    }

    boolean takeDamage(float damage) {
        health -= damage;
        return health <= 0;
    }
}

class Bullet {
    float x, y, width = 5, height = 5, speed = 500;
    float vx, vy;

    Bullet(float startX, float startY, float targetX, float targetY) {
        x = startX;
        y = startY;
        float dx = targetX - startX;
        float dy = targetY - startY;
        float distance = (float) Math.sqrt(dx * dx + dy * dy);
        vx = (dx / distance) * speed;
        vy = (dy / distance) * speed;
    }

    void update() {
        x += vx * Gdx.graphics.getDeltaTime();
        y += vy * Gdx.graphics.getDeltaTime();
    }

    boolean isOffScreen() {
        return x < 0 || x > 800 || y < 0 || y > 600;
    }
}

