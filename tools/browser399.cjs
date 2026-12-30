// 仅在本地显式指定 CHROME_PATH 时生效。
const {chromium}=require('playwright');
const launch=chromium.launch.bind(chromium);
chromium.launch=options=>launch({...options,executablePath:process.env.CHROME_PATH,headless:true});
