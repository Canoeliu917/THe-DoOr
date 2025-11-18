<!DOCTYPE html>
<html lang="zh-CN">
<head>
	<meta charset="UTF-8">
	<meta name="viewport" content="width=device-width, initial-scale=1.0">
	<title>文字流动交互效果</title>
	<script src="https://cdnjs.cloudflare.com/ajax/libs/p5.js/1.4.0/p5.js"></script>
	<style>
		body {
			margin: 0;
			padding: 0;
			background-color: #f0f0f0;
			font-family: 'SimSun', '宋体', serif;
			overflow: hidden;
			display: flex;
			justify-content: center;
			align-items: center;
			height: 100vh;
		}
		#canvas-container {
			position: relative;
			width: 100%;
			height: 100%;
		}
		.instructions {
			position: absolute;
			top: 20px;
			left: 20px;
			background-color: rgba(255, 255, 255, 0.8);
			padding: 10px 15px;
			border-radius: 5px;
			font-size: 14px;
			box-shadow: 0 2px 5px rgba(0,0,0,0.1);
			z-index: 10;
		}
	</style>
</head>
<body>
	<div class="instructions">移动鼠标使文字流动</div>
	<div id="canvas-container"></div>

	<script>
		// 文字内容 - 基于提供的图片内容
		const textLines = [
			"林逋，北宋隐逸诗人，以梅妻鹤子闻名",
			"其词作《长相思》流传至今",
			"据《梦溪笔谈》卷十七记载",
			"时人称赞其《点绛唇》",
			"有梅尧臣、欧阳修之风",
			"《诉衷情》中咏春草",
			"金谷年年，乱生春色谁为主？",
			"书中的河流山林遗留下来的词只有三首",
			"其中'南北东西路'我尤为喜欢",
			"这里的热闹早没了，可思绪日日照常来"
		];

		let particles = [];
		let font;
		let mousePos;
		let lastMousePos;

		function preload() {
			// 加载中文字体
			font = loadFont('https://fonts.googleapis.com/css2?family=Noto+Serif+SC&display=swap');
		}

		function setup() {
			const canvas = createCanvas(windowWidth, windowHeight);
			canvas.parent('canvas-container');
            
			// 初始化鼠标位置
			mousePos = createVector(width/2, height/2);
			lastMousePos = createVector(width/2, height/2);
            
			// 创建文字粒子
			createTextParticles();
            
			// 设置文字样式
			textFont('SimSun, serif');
			textSize(16);
			textAlign(CENTER, CENTER);
		}

		function createTextParticles() {
			particles = [];
            
			// 将每行文字拆分为单个字符
			for (let i = 0; i < textLines.length; i++) {
				const line = textLines[i];
				const yPos = height * 0.2 + i * 40;
                
				for (let j = 0; j < line.length; j++) {
					const char = line.charAt(j);
					const xPos = width * 0.2 + j * 20;
                    
					particles.push(new TextParticle(char, xPos, yPos));
				}
			}
		}

		function draw() {
			background(240);
            
			// 计算鼠标移动向量
			const mouseDelta = p5.Vector.sub(mousePos, lastMousePos);
			lastMousePos.set(mousePos);
            
			// 更新和显示所有粒子
			for (let particle of particles) {
				particle.update(mouseDelta);
				particle.display();
			}
            
			// 绘制连接线
			drawConnections();
		}

		function mouseMoved() {
			mousePos.set(mouseX, mouseY);
			return false;
		}

		function drawConnections() {
			stroke(150, 150, 150, 50);
			strokeWeight(0.5);
            
			// 连接相近的粒子
			for (let i = 0; i < particles.length; i++) {
				for (let j = i + 1; j < particles.length; j++) {
					const p1 = particles[i];
					const p2 = particles[j];
					const distance = p5.Vector.dist(p1.pos, p2.pos);
                    
					if (distance < 50) {
						line(p1.pos.x, p1.pos.y, p2.pos.x, p2.pos.y);
					}
				}
			}
		}

		// 文字粒子类
		class TextParticle {
			constructor(char, x, y) {
				this.char = char;
				this.originalPos = createVector(x, y);
				this.pos = createVector(x, y);
				this.vel = createVector(0, 0);
				this.acc = createVector(0, 0);
				this.size = 16;
				this.maxSpeed = 2;
				this.maxForce = 0.1;
				this.mouseRadius = 100;
			}
            
			update(mouseDelta) {
				// 计算鼠标影响
				const mouseDist = p5.Vector.dist(this.pos, mousePos);
                
				if (mouseDist < this.mouseRadius) {
					// 鼠标附近的粒子受到排斥力
					const force = p5.Vector.sub(this.pos, mousePos);
					force.normalize();
					force.mult(0.5);
					this.applyForce(force);
                    
					// 同时受到鼠标移动方向的影响
					const flowForce = mouseDelta.copy();
					flowForce.mult(0.1);
					this.applyForce(flowForce);
				}
                
				// 回归原位的力
				const returnForce = p5.Vector.sub(this.originalPos, this.pos);
				returnForce.mult(0.05);
				this.applyForce(returnForce);
                
				// 更新物理状态
				this.vel.add(this.acc);
				this.vel.limit(this.maxSpeed);
				this.pos.add(this.vel);
				this.acc.mult(0);
			}
            
			applyForce(force) {
				this.acc.add(force);
			}
            
			display() {
				fill(50);
				noStroke();
				textSize(this.size);
				text(this.char, this.pos.x, this.pos.y);
			}
		}

		function windowResized() {
			resizeCanvas(windowWidth, windowHeight);
			createTextParticles();
		}
	</script>
</body>
</html>
