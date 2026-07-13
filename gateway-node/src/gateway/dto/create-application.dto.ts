import { IsOptional, IsString, IsUrl } from 'class-validator';

export class CreateApplicationDto {
  @IsString()
  name!: string;

  @IsOptional()
  @IsString()
  owner_team?: string;

  @IsOptional()
  @IsUrl()
  repo_url?: string;
}
