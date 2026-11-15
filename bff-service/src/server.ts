import express, { Request, Response, NextFunction } from 'express';
import dotenv from 'dotenv';
import axios from 'axios';

dotenv.config();

const app = express();
app.use(express.json());

const PORT = process.env.PORT || 3000;
const PRIVATE_UPSTREAM_URL = process.env.PRIVATE_UPSTREAM_URL;
const INTERNAL_SYSTEM_API_KEY = process.env.INTERNAL_SYSTEM_API_KEY;

interface AuthenticatedRequest extends Request {
  userRole?: string;
}

const accessControlMiddleware = (req: AuthenticatedRequest, res: Response, next: NextFunction): void => {
  const authHeader = req.headers.authorization;

  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    res.status(401).json({ error: 'Acesso não autorizado: Token ausente' });
    return;
  }

  const token = authHeader.split(' ')[1];
  if (token === 'user_valid_token') {
    req.userRole = 'USER';
    next();
  } else if (token === 'admin_valid_token') {
    req.userRole = 'ADMIN';
    next();
  } else {
    res.status(403).json({ error: 'Acesso negado: Credenciais inválidas' });
  }
};

const requireAdmin = (req: AuthenticatedRequest, res: Response, next: NextFunction): void => {
  if (req.userRole !== 'ADMIN') {
    res.status(403).json({ error: 'Ação restrita a administradores' });
    return;
  }
  next();
};

app.post('/api/campaigns/update', accessControlMiddleware, requireAdmin, async (req: Request, res: Response): Promise<void> => {
  try {
    const upstreamResponse = await axios.post(
      `${PRIVATE_UPSTREAM_URL}/campaigns/update`,
      req.body,
      {
        headers: {
          'Content-Type': 'application/json',
          'X-Internal-API-Key': INTERNAL_SYSTEM_API_KEY
        }
      }
    );
    res.status(upstreamResponse.status).json(upstreamResponse.data);
  } catch (error: any) {
    const statusCode = error.response?.status || 500;
    const message = error.response?.data || { error: 'Falha na comunicação com o serviço upstream' };
    res.status(statusCode).json(message);
  }
});

app.listen(PORT, () => {
  console.log(`BFF Gateway rodando na porta ${PORT}`);
});
