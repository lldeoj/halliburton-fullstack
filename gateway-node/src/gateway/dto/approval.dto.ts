import { IsString, IsInt } from 'class-validator';

export class ApprovalDto {
  @IsInt()
  release_id!: number;

  @IsString()
  approver_email!: string;

  @IsString()
  outcome!: string;

  @IsString()
  notes?: string;
}
