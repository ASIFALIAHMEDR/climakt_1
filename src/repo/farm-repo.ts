import { db } from '../utils/db';
export const farmRepo = {
  async create({ name, ownerId, geometry }: { name: string; ownerId?: string; geometry: any }) {
    const result = await db.one(
      `INSERT INTO farms (name, owner_id, geom) VALUES ($1, $2, ST_SetSRID(ST_GeomFromGeoJSON($3::json), 4326)) RETURNING *`,
      [name, ownerId || null, JSON.stringify(geometry)]
    );
    return result;
  },
};
