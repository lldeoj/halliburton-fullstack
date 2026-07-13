import { IsString, IsEnum } from 'class-validator';
import { EnvEnum } from '../enums/env.enum';

export class PromoteDto {
  @IsEnum(EnvEnum)
  target_env!: EnvEnum;
}
