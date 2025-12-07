import { farmRepo } from '../repo/farm-repo';
import { queueClient } from '../utils/queue-client';
import { v4 as uuidv4 } from 'uuid';

export const farmService = {
  async enqueueBaselineJob(payload: { name: string, ownerId?: string, geometry: any }) {
    const farm = await farmRepo.create({ name: payload.name, ownerId: payload.ownerId, geometry: payload.geometry });
    const jobId = uuidv4();
    // push job to Redis / RabbitMQ with message {jobId, type: 'baseline', farmId: farm.id}
    await queueClient.enqueue('baseline', { jobId, farmId: farm.id, geometry: payload.geometry });
    return { id: jobId, farmId: farm.id };
  },
};
