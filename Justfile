serve: watch
	npx browser-sync start --server build --files build/index.html

validate:
	npx resumed validate

build: validate
	mkdir -p build
	uv run python build_elegant.py --json resume.json --template elegant_cv.html --out-html build/index.html

deploy: build
	npx netlify deploy -s rrees-resume --dir build

deploy-live: deploy
	npx netlify deploy -s rrees-resume --dir build --prod

publish:
	npx resume publish

watch:
	watchexec -w resume.json 'make build' &
