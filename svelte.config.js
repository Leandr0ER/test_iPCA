import adapter from '@sveltejs/adapter-static';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
		// adapter-static is required for GitHub Pages
		adapter: adapter({
			// default output directory is 'build'
			pages: 'build',
			assets: 'build',
			fallback: '404.html',
			precompress: false,
			strict: true
		}),
		paths: {
			// If your repo is named 'test_iPCA', set this to '/test_iPCA'
			// If deploying to a custom domain or root, leave as empty string
			base: process.env.NODE_ENV === 'production' ? '' : '',
		}
	}
};

export default config;
