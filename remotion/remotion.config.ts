import fs from 'node:fs';
import { Config } from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
Config.setChromiumOpenGlRenderer('angle');
Config.setConcurrency(4);

// Private compositions (not in git) live in src/local/ with their own entry.
if (fs.existsSync('src/local/index.ts')) Config.setEntryPoint('src/local/index.ts');
