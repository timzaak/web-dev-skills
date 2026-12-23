# Web Demo 测试包模板

仅在 `t-init --web-demo` 时读取。按项目真实环境适配并保留已有配置，禁止写入默认业务登录、数据库、构建、端口或启动值；URL、身份与数据 fixture 取自项目文档，未确认缺口标明不默认实现。

## demo/package.json

```json
{
  "name": "project-web-demo",
  "private": true,
  "type": "module",
  "scripts": {
    "test": "playwright test",
    "type-check": "tsc --noEmit",
    "lint": "eslint e2e/"
  }
}
```

依赖按项目锁文件与兼容版本安装锁定：`@playwright/test`、`typescript`、ESLint + 适用 TS parser、`playwright-unified-logger`（模板不固定版本，日志 fixture 导入以包实际 exports 为准）。

## demo/playwright.config.ts

```typescript
import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  use: {
    baseURL: process.env.DEMO_BASE_URL,
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
    video: 'retain-on-failure',
  },
})
```

无默认端口；真实故事前校验 `DEMO_BASE_URL` 或复用项目 URL 配置。外部管理环境/fixture 时 runner 传 `--no-auto-env`。

## demo/tsconfig.json

```json
{
  "compilerOptions": {
    "target": "ESNext",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "noEmit": true,
    "types": ["node"]
  },
  "include": ["e2e/**/*.ts", "playwright.config.ts"]
}
```

ESLint 复用项目兼容配置并覆盖 `demo/e2e/`；`.gitignore` 仅增补忽略 `node_modules`、`test-results`、`playwright-report`，不覆盖既有规则。

## demo/e2e/smoke.e2e.ts

```typescript
import { test, expect } from 'playwright-unified-logger/fixtures'

test('browser and logger smoke', async ({ page }) => {
  await page.setContent('<main><h1>Demo infrastructure ready</h1></main>')
  await expect(page.getByRole('heading')).toHaveText('Demo infrastructure ready')
})
```

仅验证浏览器与日志通路（先核对包 exports）；真实故事、认证与数据准备/清理由 `web-demo` 阶段交付并 accept，初始化不虚构。

## 完成门禁

安装与锁文件、`lint`、`type-check`、独立 smoke 全通过；runner 生成独立 run 日志且截图/trace 可用；`scripts/index.md` 记录 URL、身份、环境与数据隔离，未配置的真实故事能力标注缺口。
