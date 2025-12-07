import { Request, Response } from 'express';
import { practiceService } from '../../services/practice-service';

// Twilio will POST to /api/v1/whatsapp/webhook
export async function whatsappWebhookHandler(req: Request, res: Response) {
  try {
    const from = req.body.From;
    const body = req.body.Body;
    const mediaCount = parseInt(req.body.NumMedia || '0', 10);
    const media = [];
    for (let i = 0; i < mediaCount; i++) {
      media.push({ url: req.body[`MediaUrl${i}`], contentType: req.body[`MediaContentType${i}`] });
    }
    await practiceService.handleIncoming({ from, body, media });
    // respond with TwiML or 200
    res.set('Content-Type', 'text/xml');
    res.send(`<Response><Message>Thanks! Your response is recorded.</Message></Response>`);
  } catch (err) {
    res.status(500).send('error');
  }
}
