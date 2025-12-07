// kebab-case file name: farm-controller.ts
import { Request, Response, NextFunction } from 'express';
import { farmService } from '../../services/farm-service';

export async function postBaselineHandler(req: Request, res: Response, next: NextFunction) {
  try {
    // Accept GeoJSON or KML converted to GeoJSON on client
    const { name, ownerId, geometry } = req.body;
    // validate payload using common validators (zod)
    const job = await farmService.enqueueBaselineJob({ name, ownerId, geometry });
    res.status(202).json({ jobId: job.id, status: 'queued', message: 'Baseline job accepted' });
  } catch (err) {
    next(err);
  }
}
