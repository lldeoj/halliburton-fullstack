import { IsOptional, IsString, IsEnum, IsInt } from 'class-validator';
import { EnvEnum } from '../enums/env.enum';

export class CreateReleaseDto {
  @IsInt()
  application_id!: number;

  @IsString()
  version!: string;

  @IsEnum(EnvEnum)
  env!: EnvEnum;

  @IsOptional()
  @IsString()
  evidence_url?: string;
}
