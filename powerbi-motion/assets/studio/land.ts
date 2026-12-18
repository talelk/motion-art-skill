import { feature } from "topojson-client";
import world from "world-atlas/countries-110m.json";
/** Natural Earth 1:110m outlines (public domain), bundled so no map tiles are requested. */
export const land: any = feature(world as any, (world as any).objects.countries);
